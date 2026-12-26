from bvh import Bvh
import numpy as np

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

if __name__ == "__main__":
    bvh_file_path = r'experiments/motions/shoulder.bvh'  # Update with your BVH file path
    target_joint_name = 'r_hand_JNT'  # Specify the joint whose coordinates you want to calculate
    joint_positions = get_joint_positions(bvh_file_path, target_joint_name)
    if joint_positions is not None:
        print(f"Coordinates of '{target_joint_name}':")
        for i, position in enumerate(joint_positions):
            float_formatter = "{:.3f},".format
            np.set_printoptions(formatter={'float_kind':float_formatter})
            print(position)
