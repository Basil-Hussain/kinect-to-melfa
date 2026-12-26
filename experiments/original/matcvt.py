import numpy as np
from bvh import Bvh

def euler_to_matrix(rotation):
    """Convert Euler angles to a 3x3 rotation matrix."""
    x, y, z = np.radians(np.array(rotation, dtype=float))  # Convert to numerical values
    cx, sx = np.cos(x), np.sin(x)
    cy, sy = np.cos(y), np.sin(y)
    cz, sz = np.cos(z), np.sin(z)

    # Rotation order: ZYX
    rot_x = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    rot_y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rot_z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])

    return np.dot(np.dot(rot_z, rot_y), rot_x)

def bvh_to_matrices(bvh_file_path):
    with open(bvh_file_path, 'r') as f:
        bvh_data = Bvh(f.read())

    frames = bvh_data.frames
    joints = bvh_data.get_joints()

    matrices = []

    for frame in frames:
        matrix = np.eye(4)  # Identity matrix
        idx = 0
        for joint in joints:
            if joint is not None:
                rotation = frame[idx:idx + 3]
                idx += 3
                joint_matrix = np.eye(4)
                joint_matrix[:3, :3] = euler_to_matrix(rotation)
                matrix = np.dot(matrix, joint_matrix)

        matrices.append(matrix)

    print(matrices)
    return matrices


# Example usage with raw string literal
if __name__ == "__main__":
    bvh_file_path = r'experiments/motions/final.bvh'
    matrices = bvh_to_matrices(bvh_file_path)

    # Now 'matrices' contains the transformation matrices for each frame in the BVH file
