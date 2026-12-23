"""
Face Cropper Module for Deepfake Detection.
Extracts aligned, margin-expanded 224x224 facial crops from image frames and video streams.
Margin expansion preserves facial boundary seams essential for detecting FaceSwap and blending artifacts.
"""

from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any, Union
import cv2
import numpy as np
from PIL import Image


class FaceCropper:
    """
    Robust face detection and aligned cropping engine.
    Supports OpenCV Haar Cascades with graceful center-crop fallback.
    """

    def __init__(
        self,
        target_size: Tuple[int, int] = (224, 224),
        margin: float = 0.25,
        min_face_size: Tuple[int, int] = (40, 40)
    ):
        """
        Args:
            target_size: Desired output dimensions (width, height), default (224, 224).
            margin: Fractional margin padding around detected face (default 0.25 = 25%).
                    Boundary expansion is vital to preserve face-swap blending seams.
            min_face_size: Minimum face detection window (width, height).
        """
        self.target_size = target_size
        self.margin = margin
        self.min_face_size = min_face_size

        # Initialize Haar Cascade classifier safely across OpenCV packaging variants
        cascade_cls = getattr(cv2, "CascadeClassifier", None)
        data_mod = getattr(cv2, "data", None)
        haarcascades = getattr(data_mod, "haarcascades", None) if data_mod is not None else None
        if cascade_cls is not None and haarcascades:
            cascade_path = haarcascades + "haarcascade_frontalface_default.xml"
            self.face_cascade = cascade_cls(cascade_path)
            if self.face_cascade.empty():
                alt_path = haarcascades + "haarcascade_frontalface_alt2.xml"
                self.face_cascade = cascade_cls(alt_path)
        else:
            self.face_cascade = None

    def detect_face_bbox(self, frame_bgr: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """
        Detects the primary (largest) face in a BGR frame.
        Returns: (x, y, w, h) bounding box or None if no face detected.
        """
        if frame_bgr is None or frame_bgr.size == 0:
            return None

        if self.face_cascade is None or self.face_cascade.empty():
            return None

        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        # CLAHE histogram equalization to improve detection in poor lighting
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)

        try:
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=self.min_face_size,
                flags=cv2.CASCADE_SCALE_IMAGE
            )
        except Exception:
            return None

        if faces is None or len(faces) == 0:
            return None

        # Return the largest face by area
        largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
        return tuple(map(int, largest_face))

    def crop_face(
        self,
        frame_bgr: np.ndarray,
        return_rgb: bool = True
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Extracts an aligned, margin-expanded face crop from a frame.
        If no face is detected, gracefully falls back to a central square crop.

        Returns:
            cropped_image: Resized (target_size[0], target_size[1], 3) uint8 array.
            metadata: Dict with detection status, bounding box, and fallback flag.
        """
        h_img, w_img = frame_bgr.shape[:2]
        bbox = self.detect_face_bbox(frame_bgr)
        is_fallback = False

        if bbox is not None:
            x, y, w, h = bbox
            # Apply margin expansion
            margin_x = int(w * self.margin)
            margin_y = int(h * self.margin)

            x1 = max(0, x - margin_x)
            y1 = max(0, y - margin_y)
            x2 = min(w_img, x + w + margin_x)
            y2 = min(h_img, y + h + margin_y)

            face_crop = frame_bgr[y1:y2, x1:x2]
        else:
            # Fallback: Center-square crop
            is_fallback = True
            crop_dim = min(h_img, w_img)
            x1 = (w_img - crop_dim) // 2
            y1 = (h_img - crop_dim) // 2
            x2 = x1 + crop_dim
            y2 = y1 + crop_dim
            face_crop = frame_bgr[y1:y2, x1:x2]
            bbox = (x1, y1, crop_dim, crop_dim)

        # Standardize resize with bicubic interpolation
        resized = cv2.resize(face_crop, self.target_size, interpolation=cv2.INTER_CUBIC)

        if return_rgb:
            resized = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)

        metadata = {
            "face_detected": not is_fallback,
            "fallback_center_crop": is_fallback,
            "bbox": {"x": int(bbox[0]), "y": int(bbox[1]), "w": int(bbox[2]), "h": int(bbox[3])},
            "output_size": self.target_size,
            "original_frame_shape": (h_img, w_img)
        }

        return resized, metadata

    def process_video(
        self,
        video_path: Union[str, Path],
        max_frames: int = 16,
        output_dir: Optional[Union[str, Path]] = None
    ) -> List[Dict[str, Any]]:
        """
        Extracts evenly spaced face crops across a video file.

        Args:
            video_path: Path to MP4, AVI, or MOV video.
            max_frames: Number of evenly spaced frames to extract (default 16).
            output_dir: Optional directory to persist extracted JPEG crops.

        Returns:
            List of dicts with frame index, crop array/path, and metadata.
        """
        video_path = Path(video_path)
        if not video_path.is_file():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

        if total_frames <= 0:
            cap.release()
            raise ValueError(f"Video contains 0 frames: {video_path}")

        sample_count = min(max_frames, total_frames)
        frame_indices = np.linspace(0, total_frames - 1, num=sample_count, dtype=int)

        if output_dir:
            out_path = Path(output_dir)
            out_path.mkdir(parents=True, exist_ok=True)

        results = []
        for i, f_idx in enumerate(frame_indices):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(f_idx))
            ret, frame = cap.read()
            if not ret or frame is None:
                continue

            crop_rgb, meta = self.crop_face(frame, return_rgb=True)
            timestamp_sec = round(float(f_idx / fps), 3)

            saved_file_path = None
            if output_dir:
                filename = f"crop_{i:02d}_frame_{f_idx:06d}.jpg"
                crop_dest = out_path / filename
                # Save as RGB -> BGR for cv2.imwrite
                cv2.imwrite(str(crop_dest), cv2.cvtColor(crop_rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
                saved_file_path = str(crop_dest)

            results.append({
                "sequence_index": i,
                "frame_index": int(f_idx),
                "timestamp_seconds": timestamp_sec,
                "crop_rgb": crop_rgb,
                "crop_file": saved_file_path,
                "metadata": meta
            })

        cap.release()
        return results


def crop_face_from_frame(
    frame: np.ndarray,
    target_size: Tuple[int, int] = (224, 224),
    margin: float = 0.25
) -> np.ndarray:
    """Convenience function: extracts a single 224x224 RGB face crop."""
    cropper = FaceCropper(target_size=target_size, margin=margin)
    crop, _ = cropper.crop_face(frame, return_rgb=True)
    return crop


def crop_video_faces(
    video_path: Union[str, Path],
    max_frames: int = 16,
    target_size: Tuple[int, int] = (224, 224),
    margin: float = 0.25,
    output_dir: Optional[Union[str, Path]] = None
) -> List[Dict[str, Any]]:
    """Convenience function: extracts face crops across a video stream."""
    cropper = FaceCropper(target_size=target_size, margin=margin)
    return cropper.process_video(video_path, max_frames=max_frames, output_dir=output_dir)
