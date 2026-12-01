"""
Professional Hash Cracker - Flask Backend
A multithreaded hash cracking tool for educational purposes.
"""

import os
import sys
import json
import hashlib
import time
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional, Dict, Any

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max upload

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global state for cracking process
cracking_state: Dict[str, Any] = {
    'running': False,
    'stop_event': threading.Event(),
    'thread': None,
    'result': None,
    'progress': {
        'hashes_tested': 0,
        'hashes_per_second': 0,
        'progress_percent': 0,
        'elapsed_time': 0,
        'total_lines': 0,
        'current_password': '',
        'remaining_time': 0,
        'chunks_processed': 0,
        'total_chunks': 0
    }
}


class HashEngine:
    """Hash generation and verification engine supporting multiple algorithms."""
    
    @staticmethod
    def md4(data: str) -> str:
        """
        Generate MD4 hash.
        
        Args:
            data: Input string to hash
            
        Returns:
            Hexadecimal MD4 hash string
        """
        import hashlib
        if hasattr(hashlib, 'md4'):
            return hashlib.md4(data.encode('utf-8')).hexdigest()
        # Fallback for Python versions without built-in md4
        from Crypto.Hash import MD4
        return MD4.new(data.encode('utf-8')).hexdigest()
    
    @staticmethod
    def ntlm(password: str) -> str:
        """
        Generate NTLM hash (MD4 of UTF-16LE encoded password).
        
        Args:
            password: Input password
            
        Returns:
            Hexadecimal NTLM hash string
        """
        import hashlib
        utf16le = password.encode('utf-16le')
        if hasattr(hashlib, 'md4'):
            return hashlib.md4(utf16le).hexdigest()
        from Crypto.Hash import MD4
        return MD4.new(utf16le).hexdigest()
    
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
        
        hash_functions = {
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
            raise ValueError(f"Unsupported hash type: {hash_type}")
        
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
            generated = HashEngine.generate_hash(plaintext, hash_type)
            return generated.lower() == target_hash.lower()
        except Exception:
            return False


def count_lines(file_path: str) -> int:
    """
    Count lines in a file efficiently for progress tracking.
    
    Args:
        file_path: Path to file
        
    Returns:
        Number of lines in file
    """
    try:
        with open(file_path, 'rb') as f:
            return sum(1 for _ in f)
    except Exception:
        return 0


def crack_hash_worker(file_path: str, target_hash: str, hash_type: str, 
                      num_threads: int, stop_event: threading.Event) -> Optional[str]:
    """
    Worker function for hash cracking with multithreading support and real-time progress.
    
    Args:
        file_path: Path to wordlist file
        target_hash: Hash to crack
        hash_type: Type of hash
        num_threads: Number of worker threads
        stop_event: Event to signal stopping
        
    Returns:
        Cracked password if found, None otherwise
    """
    total_lines = count_lines(file_path)
    start_time = time.time()
    hashes_tested = 0
    found_password = None
    current_password = ""
    lock = threading.Lock()
    chunk_count = 0
    last_update_time = start_time
    
    def process_chunk(chunk):
        """Process a chunk of passwords from the wordlist."""
        nonlocal found_password, hashes_tested, current_password
        
        for password in chunk:
            if stop_event.is_set() or found_password is not None:
                return None
            
            password = password.strip()
            if not password:
                continue
            
            with lock:
                current_password = password
            
            if HashEngine.verify_hash(password, target_hash, hash_type):
                with lock:
                    if found_password is None:
                        found_password = password
                return password
            
            with lock:
                hashes_tested += 1
        
        return None
    
    # Read file in chunks for memory efficiency
    chunk_size = 10000
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            chunk = []
            
            for line in f:
                if stop_event.is_set() or found_password is not None:
                    break
                
                chunk.append(line)
                
                if len(chunk) >= chunk_size:
                    executor.submit(process_chunk, chunk.copy())
                    chunk = []
                    chunk_count += 1
                
                # Update progress every 0.5 seconds for real-time updates
                current_time = time.time()
                if current_time - last_update_time >= 0.5:
                    elapsed = current_time - start_time
                    hps = int(hashes_tested / elapsed) if elapsed > 0 else 0
                    progress = (hashes_tested / total_lines * 100) if total_lines > 0 else 0
                    remaining_time = (total_lines - hashes_tested) / hps if hps > 0 else 0
                    
                    with lock:
                        cracking_state['progress'].update({
                            'hashes_tested': hashes_tested,
                            'hashes_per_second': hps,
                            'progress_percent': round(progress, 2),
                            'elapsed_time': round(elapsed, 2),
                            'total_lines': total_lines,
                            'current_password': current_password,
                            'remaining_time': round(remaining_time, 2),
                            'chunks_processed': chunk_count,
                            'start_time': start_time
                        })
                    
                    last_update_time = current_time
            
            # Process remaining chunk
            if chunk and not stop_event.is_set():
                executor.submit(process_chunk, chunk)
                chunk_count += 1
    
    # Final progress update
    elapsed = time.time() - start_time
    cracking_state['progress'].update({
        'hashes_tested': hashes_tested,
        'elapsed_time': round(elapsed, 2),
        'current_password': current_password,
        'remaining_time': 0,
        'chunk_count': chunk_count,
        'start_time': start_time
    })
    
    return found_password


@app.route('/')
def index():
    """Render the main application UI."""
    return render_template('index.html')


@app.route('/api/test-hash', methods=['POST'])
def test_hash():
    """
    Generate hashes for plaintext input.
    
    Expected JSON: {"plaintext": "password123"}
    
    Returns: JSON with generated hashes for all supported algorithms
    """
    try:
        data = request.get_json()
        plaintext = data.get('plaintext', '').strip()
        
        if not plaintext:
            return jsonify({'error': 'Plaintext is required'}), 400
        
        hash_types = ['md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512', 'ntlm', 'md4']
        results = {}
        
        for hash_type in hash_types:
            try:
                results[hash_type] = HashEngine.generate_hash(plaintext, hash_type)
            except Exception as e:
                results[hash_type] = f"Error: {str(e)}"
        
        return jsonify({'plaintext': plaintext, 'hashes': results})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/start-cracking', methods=['POST'])
def start_cracking():
    """
    Start a dictionary attack on a target hash.
    
    Expected form data:
    - target_hash: Hash to crack
    - hash_type: Type of hash
    - num_threads: Number of threads (1-16)
    - wordlist: Uploaded wordlist file
    
    Returns: JSON indicating success or error
    """
    global cracking_state
    
    try:
        # Check if already running
        if cracking_state['running']:
            return jsonify({'error': 'Cracking already in progress'}), 400
        
        # Get form data
        target_hash = request.form.get('target_hash', '').strip()
        hash_type = request.form.get('hash_type', '').strip().lower()
        num_threads = int(request.form.get('num_threads', 4))
        
        # Validate inputs
        if not target_hash:
            return jsonify({'error': 'Target hash is required'}), 400
        
        if not hash_type:
            return jsonify({'error': 'Hash type is required'}), 400
        
        supported_types = ['md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512', 'ntlm', 'md4']
        if hash_type not in supported_types:
            return jsonify({'error': f'Unsupported hash type. Supported: {", ".join(supported_types)}'}), 400
        
        if not 1 <= num_threads <= 16:
            return jsonify({'error': 'Number of threads must be between 1 and 16'}), 400
        
        # Handle wordlist upload
        if 'wordlist' not in request.files:
            return jsonify({'error': 'Wordlist file is required'}), 400
        
        wordlist_file = request.files['wordlist']
        if wordlist_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file with unique name
        filename = str(uuid.uuid4()) + '_' + wordlist_file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        wordlist_file.save(file_path)
        
        # Reset state
        cracking_state['running'] = True
        cracking_state['stop_event'] = threading.Event()
        cracking_state['result'] = None
        cracking_state['progress'] = {
            'hashes_tested': 0,
            'hashes_per_second': 0,
            'progress_percent': 0,
            'elapsed_time': 0,
            'total_lines': 0,
            'current_password': '',
            'remaining_time': 0,
            'chunk_count': 0,
            'total_chunks': 0
        }
        
        # Start cracking thread
        def run_cracking():
            try:
                result = crack_hash_worker(
                    file_path, target_hash, hash_type, 
                    num_threads, cracking_state['stop_event']
                )
                cracking_state['result'] = result
            finally:
                cracking_state['running'] = False
                # Clean up uploaded file
                try:
                    os.remove(file_path)
                except Exception:
                    pass
        
        cracking_state['thread'] = threading.Thread(target=run_cracking, daemon=True)
        cracking_state['thread'].start()
        
        return jsonify({'success': True, 'message': 'Cracking started'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stop', methods=['POST'])
def stop_cracking():
    """
    Stop the current cracking operation.
    
    Returns: JSON indicating success
    """
    global cracking_state
    
    if cracking_state['running']:
        cracking_state['stop_event'].set()
    
    return jsonify({'success': True, 'message': 'Cracking stopped'})


@app.route('/api/status', methods=['GET'])
def get_status():
    """
    Get current cracking progress and status.
    
    Returns: JSON with progress information and result if available
    """
    return jsonify({
        'running': cracking_state['running'],
        'progress': cracking_state['progress'],
        'result': cracking_state['result']
    })


if __name__ == '__main__':
    # Install pycryptodome if needed for MD4/NTLM support
    try:
        import Crypto
    except ImportError:
        print("Installing pycryptodome for MD4/NTLM support...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pycryptodome"])
    
    app.run(debug=True, host='127.0.0.1', port=5000)