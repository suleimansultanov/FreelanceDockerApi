# app/core/user_service.py
from database.user_repo import UserRepository
from models.user import User
import bcrypt
import hashlib

class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
        # Bcrypt rounds - 12 is a good balance between security and performance
        self.bcrypt_rounds = 12

    def _prepare_password_for_bcrypt(self, password: str) -> bytes:
        """Prepare password for bcrypt hashing.
        
        Bcrypt has a strict 72-byte limit. If password exceeds this, we pre-hash with
        SHA-256 to maintain security while working within bcrypt's limitations.
        """
        if not isinstance(password, str):
            password = str(password)
        
        password_bytes = password.encode('utf-8')
        
        # Safety check: Ensure we never exceed 72 bytes
        # If password is longer than 72 bytes, pre-hash with SHA-256
        if len(password_bytes) > 72:
            # Pre-hash with SHA-256 and encode as hex (always 64 bytes when encoded)
            sha256_hash = hashlib.sha256(password_bytes).hexdigest()
            hashed_bytes = sha256_hash.encode('utf-8')
            # Double-check: SHA-256 hex digest is always 64 bytes
            assert len(hashed_bytes) <= 72, "Pre-hashed password still exceeds 72 bytes"
            return hashed_bytes
        
        # Additional safety: truncate if somehow we still exceed (shouldn't happen)
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
        
        return password_bytes

    def _hash_password(self, password: str) -> str:
        """Hash a password using bcrypt.
        
        Returns a bcrypt hash string that can be stored in the database.
        """
        password_bytes = self._prepare_password_for_bcrypt(password)
        
        # Final safety check before hashing
        if len(password_bytes) > 72:
            raise ValueError(f"Password preparation failed: password is {len(password_bytes)} bytes, exceeds 72-byte limit")
        
        # Generate salt and hash password
        salt = bcrypt.gensalt(rounds=self.bcrypt_rounds)
        hashed = bcrypt.hashpw(password_bytes, salt)
        
        # Return as string (bcrypt hash format)
        return hashed.decode('utf-8')

    def _verify_password(self, password: str, hashed: str) -> bool:
        """Verify a password against a bcrypt hash.
        
        Returns True if password matches, False otherwise.
        """
        try:
            password_bytes = self._prepare_password_for_bcrypt(password)
            hashed_bytes = hashed.encode('utf-8')
            
            # Try direct verification
            if bcrypt.checkpw(password_bytes, hashed_bytes):
                return True
            
            # If password is long and direct verification failed,
            # the hash might have been created with a different method
            # Try with the original password (in case it was hashed before our fix)
            if isinstance(password, str):
                original_bytes = password.encode('utf-8')
                if len(original_bytes) <= 72:
                    return bcrypt.checkpw(original_bytes, hashed_bytes)
            
            return False
        except Exception:
            return False

    def create_user(self, username: str, password: str) -> User:
        """Create a new user with hashed password."""
        hashed_password = self._hash_password(password)
        user = User(name=username, hashed_password=hashed_password)
        return self.user_repo.create(user)

    def authenticate(self, username: str, password: str):
        """Authenticate a user by username and password."""
        user = self.user_repo.get_by_username(username)
        if not user:
            return None
        if not self._verify_password(password, user.hashed_password):
            return None
        return user

    def search_users(self, query: str):
        return self.user_repo.search_by_name(query)
