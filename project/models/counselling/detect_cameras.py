import cv2

def detect_available_cameras():
    """
    Detect all available cameras on the system
    """
    print("Scanning for available cameras...\n")
    
    available_cameras = []
    
    # Check up to 10 camera indices
    for i in range(10):
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✓ Camera {i} is available")
                available_cameras.append(i)
            cap.release()
        else:
            print(f"✗ Camera {i} not available")
    
    print(f"\nAvailable camera indices: {available_cameras}")
    return available_cameras


def test_camera(camera_index):
    """
    Test a specific camera to verify it works
    """
    print(f"\nTesting camera {camera_index}...")
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"Error: Could not open camera {camera_index}")
        return False
    
    print("Press 'q' to stop testing")
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("Error: Failed to capture frame")
            break
        
        cv2.imshow(f'Camera {camera_index} Test', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print(f"Camera {camera_index} test complete")
    return True


if __name__ == "__main__":
    # First, detect all available cameras
    cameras = detect_available_cameras()
    
    if not cameras:
        print("\nNo cameras detected!")
    else:
        # Ask user which camera to test
        choice = input("\nEnter camera index to test (or press Enter to skip): ").strip()
        if choice.isdigit():
            test_camera(int(choice))
