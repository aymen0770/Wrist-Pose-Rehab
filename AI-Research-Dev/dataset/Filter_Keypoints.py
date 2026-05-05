import os

base_path = r'D:\Wrist Pose Estimation\dataset'
folders = ['train', 'valid', 'test']

# النقاط التي نريد الاحتفاظ بها (المعصم، قاعدة الأوسط، طرف الأوسط)
target_indices = [0, 9, 12]

def filter_labels():
    for folder in folders:
        label_path = os.path.join(base_path, folder, 'labels')
        if not os.path.exists(label_path):
            continue
            
        print(f"Processing folder   : {folder}...")
        
        for file in os.listdir(label_path):
            if file.endswith('.txt'):
                file_full_path = os.path.join(label_path, file)
                
                with open(file_full_path, 'r') as f:
                    lines = f.readlines()
                
                new_lines = []
                for line in lines:
                    parts = line.split()
                    if len(parts) < 5: continue
                    
                    # Bounding Box (x_center, y_center, width, height)
                    class_and_box = parts[:5]
                    
                    # All keypoints are in the format: x, y, visibility (3 values per keypoint)
                    all_kpts = parts[5:]
                    
                    filtered_kpts = []
                    for idx in target_indices:
                        start = idx * 3
                        # extract x, y, visibility for the target keypoint
                        filtered_kpts.extend(all_kpts[start : start + 3])
                    
                    # minimal format: class + box + filtered keypoints
                    new_line = " ".join(class_and_box + filtered_kpts) + "\n"
                    new_lines.append(new_line)
                
                with open(file_full_path, 'w') as f:
                    f.writelines(new_lines)

    print("Done filtering keypoints")

if __name__ == "__main__":
    filter_labels()