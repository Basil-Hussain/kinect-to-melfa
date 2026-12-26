import ezdxf
from bvh import Bvh
import numpy as np
import csv

def parse_dxf(dxf_file_path):
    dimensions = {}
    doc = ezdxf.readfile(dxf_file_path)
    # Extract dimensions from DXF file and store in 'dimensions' dictionary
    return dimensions

def scale_bvh_with_dxf(bvh_file_path, dxf_file_path):
    dimensions = parse_dxf(dxf_file_path)
    scaling_factor = dimensions.get("scaling_factor", 1.0)

    with open(bvh_file_path) as f:
        mocap = Bvh(f.read())

    scaled_end_site_positions = []
    for frame in mocap.frames:
        scaled_end_site_position = [frame[-3] * scaling_factor, frame[-2] * scaling_factor, frame[-1] * scaling_factor]
        scaled_end_site_positions.append(scaled_end_site_position)

    return scaled_end_site_positions

def save_to_csv(data, csv_file_path):
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['X', 'Y', 'Z'])
        writer.writerows(data)

if __name__ == "__main__":
    bvh_file_path = r'experiments/motions/final.bvh'  # Update with your BVH file path
    dxf_file_path = r'experiments/motions/rv8crl_dxf_e/RV-8CRL_profile.dxf'  # Update with your DXF file path
    scaled_end_site_positions = scale_bvh_with_dxf(bvh_file_path, dxf_file_path)
    if scaled_end_site_positions:
        print("End Site coordinates extracted and scaled successfully.")
        csv_file_path = 'scaled_end_site_coordinates.csv'
        save_to_csv(scaled_end_site_positions, csv_file_path)
        print(f"Scaled End Site coordinates saved to {csv_file_path}.")
    else:
        print("Error: Unable to extract or scale End Site coordinates.")
