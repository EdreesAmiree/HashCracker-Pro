"""
Hash Generation and Verification Engine
Supports multiple hashing algorithms including MD5, SHA series, NTLM, and MD4.
"""

import hashlib
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from typing import Dict, Callable, Optional, Any


class HashEngine:
    """
    A class to handle hash generation and verification for various algorithms.
    """
    
    @staticmethod
    def md4(data: str) -> str:
        """
        Generate MD4 hash.
        
        Args:
            data: Input string to hash
            
        Returns:
            Hexadecimal MD4 hash string
        """
        # Try to use hashlib's md4 if available (Python 3.9+)
        if hasattr(hashlib, 'md4'):
            return hashlib.md4(data.encode('utf-8')).hexdigest()
        
        # Fallback to pycryptodome for older Python versions
        try:
            from Crypto.Hash import MD4
            return MD4.new(data.encode('utf-8')).hexdigest()
        except ImportError:
            raise ImportError("pycryptodome is required for MD4 hashing. Install with 'pip install pycryptodome'")
    
    @staticmethod
    def ntlm(password: str) -> str:
        """
        Generate NTLM hash (MD4 of UTF-16LE encoded password).
        
        Args:
            password: Input password
            
        Returns:
            Hexadecimal NTLM hash string
        """
        utf16le = password.encode('utf-16le')
        
        if hasattr(hashlib, 'md4'):
            return hashlib.md4(utf16le).hexdigest()
        
        try:
            from Crypto.Hash import MD4
            return MD4.new(utf16le).hexdigest()
        except ImportError:
            raise ImportError("pycryptodome is required for NTLM hashing. Install with 'pip install pycryptodome'")
    
    @staticmethod
    def generate_hash(plaintext: str, hash_type: str) -> str:
        """
        Generate hash for plaintext using specified algorithm.
        
        Args:
            plaintext: Text to hash
            hash_type: Type of hash to generate (md5, sha1, sha256, etc.)
            
        Returns:
            Hexadecimal hash string
            
        Raises:
            ValueError: If hash type is not supported
        """
        hash_type = hash_type.lower()
        
        # Dictionary mapping hash types to their respective functions
        hash_functions: Dict[str, Callable[[str], str]] = {
            'md5': lambda p: hashlib.md5(p.encode()).hexdigest(),
            'sha1': lambda p: hashlib.sha1(p.encode()).hexdigest(),
            'sha224': lambda p: hashlib.sha224(p.encode()).hexdigest(),
            'sha256': lambda p: hashlib.sha256(p.encode()).hexdigest(),
            'sha384': lambda p: hashlib.sha384(p.encode()).hexdigest(),
            'sha512': lambda p: hashlib.sha512(p.encode()).hexdigest(),
            'ntlm': HashEngine.ntlm,
            'md4': HashEngine.md4
        }
        
        if hash_type not in hash_functions:
            raise ValueError(f"Unsupported hash type: {hash_type}. Supported types: {', '.join(hash_functions.keys())}")
        
        return hash_functions[hash_type](plaintext)
    
    @staticmethod
    def verify_hash(plaintext: str, target_hash: str, hash_type: str) -> bool:
        """
        Verify if plaintext matches target hash.
        
        Args:
            plaintext: Text to verify
            target_hash: Hash to compare against
            hash_type: Type of hash
            
        Returns:
            True if plaintext matches hash, False otherwise
        """
        try:
            generated_hash = HashEngine.generate_hash(plaintext, hash_type)
            return generated_hash.lower() == target_hash.lower()
        except Exception:
            return False
    
    @staticmethod
    def identify_hash_type(hash_str: str) -> Optional[str]:
        """
        Attempt to identify the hash type based on length and format.
        
        Args:
            hash_str: Hash string to identify
            
        Returns:
            Possible hash type or None if unidentifiable
        """
        hash_str = hash_str.strip().lower()
        
        # Check for valid hexadecimal characters
        if not all(c in '0123456789abcdef' for c in hash_str):
            return None
        
        # Identify by length
        hash_lengths = {
            32: 'md5',
            40: 'sha1',
            56: 'sha224',
            64: 'sha256',
            96: 'sha384',
            128: 'sha512'
        }
        
        return hash_lengths.get(len(hash_str))


class HashCracker:
    """
    Multithreaded hash cracking engine with real-time progress monitoring.
    """
    
    def __init__(self):
        self.cracking = False
        self.stop_event = threading.Event()
        self.progress = {
            'status': 'idle',
            'hashes_tested': 0,
            'hashes_per_second': 0.0,
            'progress_percent': 0.0,
            'elapsed_seconds': 0.0,
            'estimated_remaining_seconds': 0.0,
            'current_password': '',
            'chunks_processed': 0,
            'total_chunks': 0,
            'error': None
        }
        self.result = None
        self.start_time = None
        self.last_update_time = None
        self.update_interval = 0.5  # Update progress every 0.5 seconds
        self.lock = threading.Lock()
    
    def crack_hash_worker(self, target_hash: str, hash_type: str, wordlist_path: str, num_threads: int) -> None:
        """
        Worker function for hash cracking with real-time progress updates.
        
        Args:
            target_hash: Hash to crack
            hash_type: Type of hash
            wordlist_path: Path to wordlist file
            num_threads: Number of threads to use
        """
        try:
            # Initialize progress
            with self.lock:
                self.progress = {
                    'status': 'cracking',
                    'hashes_tested': 0,
                    'hashes_per_second': 0.0,
                    'progress_percent': 0.0,
                    'elapsed_seconds': 0.0,
                    'estimated_remaining_seconds': 0.0,
                    'current_password': '',
                    'chunks_processed': 0,
                    'total_chunks': 0,
                    'error': None
                }
                self.result = None
                self.start_time = time.time()
                self.last_update_time = self.start_time
            
            # Get total word count for progress calculation
            total_words = self._count_lines(wordlist_path)
            self.progress['total_chunks'] = (total_words + 10000 - 1) // 10000  # Chunks of 10,000 words
            
            # Stream wordlist line by line
            with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as wordlist:
                chunk = []
                for line_num, line in enumerate(wordlist):
                    if self.stop_event.is_set():
                        break
                    
                    # Clean up password (remove whitespace)
                    password = line.strip()
                    if not password:
                        continue
                    
                    chunk.append(password)
                    
                    # Process chunk when it reaches size limit
                    if len(chunk) >= 1000:
                        self._process_chunk(chunk, target_hash, hash_type, num_threads)
                        chunk = []
                        self.progress['chunks_processed'] += 1
                        
                        # Update progress periodically
                        current_time = time.time()
                        if current_time - self.last_update_time >= self.update_interval:
                            self._update_progress(current_time, line_num + 1, total_words)
                            self.last_update_time = current_time
                
                # Process remaining words in final chunk
                if chunk and not self.stop_event.is_set():
                    self._process_chunk(chunk, target_hash, hash_type, num_threads)
                    self.progress['chunks_processed'] += 1
            
            # Final progress update
            self._update_progress(time.time(), total_words, total_words)
            
            # Check if password was found
            if not self.stop_event.is_set() and self.result is None:
                with self.lock:
                    self.progress['status'] = 'not_found'
            
        except Exception as e:
            with self.lock:
                self.progress['error'] = str(e)
                self.progress['status'] = 'error'
        finally:
            self.cracking = False
    
    def _process_chunk(self, chunk: list, target_hash: str, hash_type: str, num_threads: int) -> None:
        """
        Process a chunk of passwords using multiple threads.
        
        Args:
            chunk: List of passwords to test
            target_hash: Hash to crack
            hash_type: Type of hash
            num_threads: Number of threads to use
        """
        # Use ThreadPoolExecutor for chunk processing
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            # Map passwords to verification tasks
            futures = {executor.submit(self._verify_single_password, password, target_hash, hash_type): password 
                      for password in chunk}
            
            # Process results as they complete
            for future in as_completed(futures):
                password = futures[future]
                
                try:
                    result = future.result()
                    with self.lock:
                        self.progress['hashes_tested'] += 1
                        self.progress['current_password'] = password
                    
                    if result:
                        # Password found
                        with self.lock:
                            self.result = password
                            self.progress['status'] = 'found'
                        self.stop_event.set()
                        return
                        
                except Exception as e:
                    with self.lock:
                        self.progress['error'] = f"Error processing password '{password}': {str(e)}"
    
    def _verify_single_password(self, password: str, target_hash: str, hash_type: str) -> bool:
        """
        Verify a single password against the target hash.
        
        Args:
            password: Password to test
            target_hash: Hash to compare against
            hash_type: Type of hash
            
        Returns:
            True if password matches, False otherwise
        """
        return HashEngine.verify_hash(password, target_hash, hash_type)
    
    def _update_progress(self, current_time: float, processed: int, total: int) -> None:
        """
        Update progress metrics.
        
        Args:
            current_time: Current timestamp
            processed: Number of passwords processed
            total: Total number of passwords
        """
        with self.lock:
            elapsed = current_time - self.start_time
            self.progress['elapsed_seconds'] = elapsed
            self.progress['progress_percent'] = (processed / total) * 100 if total > 0 else 0
            
            # Calculate hashes per second
            if elapsed > 0:
                self.progress['hashes_per_second'] = self.progress['hashes_tested'] / elapsed
            
            # Estimate remaining time
            if self.progress['hashes_per_second'] > 0:
                remaining_passwords = total - processed
                self.progress['estimated_remaining_seconds'] = remaining_passwords / self.progress['hashes_per_second']
    
    def _count_lines(self, file_path: str) -> int:
        """
        Count total lines in a file (for progress calculation).
        
        Args:
            file_path: Path to file
            
        Returns:
            Number of lines in file
        """
        count = 0
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for _ in f:
                count += 1
        return count
    
    def start_cracking(self, target_hash: str, hash_type: str, wordlist_path: str, num_threads: int = 4) -> None:
        """
        Start the hash cracking process in a background thread.
        
        Args:
            target_hash: Hash to crack
            hash_type: Type of hash
            wordlist_path: Path to wordlist file
            num_threads: Number of threads to use (default: 4)
        """
        if self.cracking:
            raise RuntimeError("Cracking is already in progress")
        
        self.stop_event.clear()
        self.cracking = True
        
        # Start cracking in background thread
        thread = threading.Thread(
            target=self.crack_hash_worker,
            args=(target_hash, hash_type, wordlist_path, num_threads)
        )
        thread.daemon = True
        thread.start()
    
    def stop_cracking(self) -> None:
        """Stop the current cracking process."""
        if self.cracking:
            self.stop_event.set()
            self.cracking = False
            with self.lock:
                self.progress['status'] = 'stopped'
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current cracking status and progress.
        
        Returns:
            Dictionary containing progress metrics
        """
        with self.lock:
            # Make a copy of progress to avoid race conditions
            return self.progress.copy()
    
    def get_result(self) -> Optional[str]:
        """
        Get the cracked password if found.
        
        Returns:
            Cracked password or None if not found
        """
        return self.result