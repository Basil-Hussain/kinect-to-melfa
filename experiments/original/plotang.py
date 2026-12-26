import matplotlib.pyplot as plt
from bvh import Bvh
import numpy as np

def radians_to_degrees(rotation):
    """Convert rotation angles from radians to degrees."""
    return [float(angle) * 180 / np.pi for angle in rotation]

def calculate_relative_angles(bvh_file_path):
    with open(bvh_file_path, 'r') as f:
        bvh_data = Bvh(f.read())

    frames = bvh_data.frames
    joints = bvh_data.get_joints()

    relative_angles = []

    for frame in frames:
        idx = 0
        frame_angles = []
        for joint in joints:
            if joint is not None:
                rotation = frame[idx:idx + 3]
                idx += 3
                frame_angles.append(radians_to_degrees(rotation))

        relative_frame_angles = []
        for i in range(len(frame_angles) - 1):
            # Calculate the relative angle between adjacent joints
            relative_angle = [frame_angles[i+1][j] - frame_angles[i][j] for j in range(3)]
            relative_frame_angles.append(relative_angle)

        relative_angles.append(relative_frame_angles)

    return relative_angles

# Example usage
if __name__ == "__main__":
    bvh_file_path = r'experiments/motions/automation.bvh'
    relative_angles = calculate_relative_angles(bvh_file_path)

    # Plot the joint angles over time
    plt.figure(figsize=(10, 6))
    for joint_idx in range(len(relative_angles[0])):
        angles = [frame[joint_idx] for frame in relative_angles]
        plt.plot(angles, label=f'Joint {joint_idx+1}')
    plt.xlabel('Frame')
    plt.ylabel('Angle (degrees)')
    plt.title('BVH Animation')
    plt.legend()
    plt.grid(True)
    plt.show()
