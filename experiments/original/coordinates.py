from bvh import Bvh
import numpy as np
import csv

def get_joint_positions(bvh_file_path, target_joint_name):
    with open(bvh_file_path) as f:
        mocap = Bvh(f.read())

    target_joint_index = None
    for i, joint_name in enumerate(mocap.get_joints_names()):
        if joint_name == target_joint_name:
            target_joint_index = i
            break

    positions = []
    for frame in mocap.frames:
        joint_data = frame[target_joint_index * 3: (target_joint_index + 1) * 3]
        joint_position = np.array(joint_data, dtype=float) * 10  # Convert cm to mm
        positions.append(joint_position)

    return positions

def save_to_csv(data, csv_file_path):
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['X', 'Y', 'Z'])
        writer.writerows(data)


if __name__ == "__main__":
    bvh_file_path = r'experiments/motions/BrekelKinect_capture30_04_2024_19_02_17.bvh'  # Update with your BVH file path
    target_joint_name = 'RightHand'  # Specify the joint whose coordinates you want to calculate
    joint_positions = get_joint_positions(bvh_file_path, target_joint_name)
    csv_file_path = 'Coordinates.csv'
    save_to_csv(joint_positions, csv_file_path)
    print(f"Scaled End Site coordinates saved to {csv_file_path}.")
    if joint_positions is not None:
        print(f"Coordinates of '{target_joint_name}':")
        for i, position in enumerate(joint_positions):
            print(f"Frame {i + 1}: {position}")
