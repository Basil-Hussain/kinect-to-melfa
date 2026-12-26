from bvh import Bvh
import math
import numpy as np

def string_to_degrees(rotation):
    """Convert rotation angles from string to degrees."""
    return [float(angle) for angle in rotation]

def extract_joint_angles(bvh_file_path):
    with open(bvh_file_path, 'r') as f:
        bvh_data = Bvh(f.read())

    frames = bvh_data.frames
    joints = bvh_data.get_joints()

    all_angles = []

    for frame_idx, frame in enumerate(frames, start=1):
        idx = 3
        frame_angles = []
        for joint in joints:
            if joint is not None:
                rotation = frame[idx:idx + 3]
                idx += 3
                frame_angles.append(string_to_degrees(rotation))

        all_angles.append((frame_idx, frame_angles))

    return all_angles

def compensate_angles(angle_list):
    """Compensate 3D angles to 2D angles (X-Z plane) using axis-angle representation"""
    # Assuming angle_list is a list of 3 angles (x, y, z)
    x, y, z = angle_list
    angle = np.linalg.norm(angle_list)  # angle of rotation
    axis = angle_list / angle  # unit vector along the axis of rotation
    if axis[1] == 0:  # avoid division by zero
        yaw = 0
    else:
        yaw = math.atan2(axis[2], axis[1])  # yaw (around Y-axis)
    pitch = math.atan2(x, math.sqrt(y**2 + z**2))  # pitch (around X-axis)
    return [yaw, pitch]

def print_joint_angles(joint_angles):
    for frame_idx, angles in joint_angles:
        print(f"Frame {frame_idx}:")
        for joint_idx, angle_list in enumerate(angles[1:], start=1):
            if joint_idx == 1:  # Compensate angles for Joint 1
                compensated_angles = compensate_angles(angle_list)
                formatted_angles = [f"{angle:.3f}" for angle in compensated_angles]
                print(f"  Joint {joint_idx}: {' '.join(formatted_angles)} degrees")
            else:
                non_zero_angles = [angle for angle in angle_list if angle != 0]
                formatted_angles = [f"{angle:.3f}" for angle in non_zero_angles]
                if formatted_angles:
                    print(f"  Joint {joint_idx}: {' '.join(formatted_angles)} degrees")
        print()

def write_joint_angles_to_file(joint_angles, file_path):
    with open(file_path, 'w') as f:
        for frame_idx, angles in joint_angles:
            f.write(f"Frame {frame_idx}:\n")
            for joint_idx, angle_list in enumerate(angles[1:], start=1):
                if joint_idx == 1:  # Compensate angles for Joint 1
                    compensated_angles = compensate_angles(angle_list)
                    formatted_angles = [f"{angle:.3f}" for angle in compensated_angles]
                    f.write(f"  Joint {joint_idx}: {formatted_angles} degrees\n")
                else:
                    non_zero_angles = [angle for angle in angle_list if angle != 0]
                    formatted_angles = [f"{angle:.3f}" for angle in non_zero_angles]
                    if formatted_angles:
                        f.write(f"  Joint {joint_idx}: {formatted_angles} degrees\n")
            f.write("\n")

# Example usage
if __name__ == "__main__":
    bvh_file_path = r'experiments/motions/Robot_shoulder.bvh'
    joint_angles = extract_joint_angles(bvh_file_path)

    # Example usage
    output_file_path = "angles_output.txt"
    write_joint_angles_to_file(joint_angles, output_file_path)

    print_joint_angles(joint_angles)
