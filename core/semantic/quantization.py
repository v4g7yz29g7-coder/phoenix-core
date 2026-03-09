"""
FP16/Binary квантизация векторов.
OpenSearch 3.4+ memory-optimized search.
"""
import numpy as np
from typing import List, Union
import struct

class VectorQuantizer:
    """Квантизация векторов для экономии памяти"""
    
    def __init__(self, mode: str = 'fp16'):
        """
        mode: 'fp16', 'int8', 'binary'
        """
        self.mode = mode
        
    def compress(self, vector: List[float]) -> Union[bytes, List[int]]:
        """Сжать вектор"""
        if self.mode == 'fp16':
            return self._to_fp16(vector)
        elif self.mode == 'int8':
            return self._to_int8(vector)
        elif self.mode == 'binary':
            return self._to_binary(vector)
        else:
            raise ValueError(f"Unknown mode: {self.mode}")
    
    def decompress(self, compressed) -> List[float]:
        """Восстановить вектор из сжатого"""
        if self.mode == 'fp16':
            return self._from_fp16(compressed)
        elif self.mode == 'int8':
            return self._from_int8(compressed)
        elif self.mode == 'binary':
            return self._from_binary(compressed)
    
    def _to_fp16(self, vector: List[float]) -> bytes:
        """FP16 квантизация (2 байта на число)"""
        # Конвертируем float32 в float16
        arr = np.array(vector, dtype=np.float32)
        arr_f16 = arr.astype(np.float16)
        return arr_f16.tobytes()
    
    def _from_fp16(self, data: bytes) -> List[float]:
        """Восстановить из FP16"""
        arr_f16 = np.frombuffer(data, dtype=np.float16)
        return arr_f16.astype(np.float32).tolist()
    
    def _to_int8(self, vector: List[float]) -> List[int]:
        """INT8 квантизация (1 байт на число)"""
        arr = np.array(vector)
        # Масштабируем в диапазон [-128, 127]
        max_val = np.max(np.abs(arr))
        if max_val > 0:
            scaled = (arr / max_val * 127).astype(np.int8)
        else:
            scaled = np.zeros_like(arr, dtype=np.int8)
        return scaled.tolist()
    
    def _from_int8(self, compressed: List[int]) -> List[float]:
        """Восстановить из INT8"""
        return np.array(compressed, dtype=np.float32) / 127.0
    
    def _to_binary(self, vector: List[float]) -> List[int]:
        """Бинарная квантизация (1 бит на число)"""
        arr = np.array(vector)
        return (arr > 0).astype(np.int32).tolist()
    
    def _from_binary(self, compressed: List[int]) -> List[float]:
        """Восстановить из бинарного (приблизительно)"""
        return [1.0 if x > 0 else -1.0 for x in compressed]
    
    @staticmethod
    def memory_saved(mode: str) -> float:
        """Процент экономии памяти"""
        savings = {
            'fp16': 0.5,    # в 2 раза меньше
            'int8': 0.75,   # в 4 раза меньше
            'binary': 0.97  # в 32 раза меньше
        }
        return savings.get(mode, 0.0)
