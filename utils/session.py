class Session:
    _instance = None
    current_user = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Session, cls).__new__(cls)
        return cls._instance
    
    def login(self, user_id, username, role_id, role_name, full_name):
        self.current_user = {
            'user_id': user_id,
            'username': username,
            'role_id': role_id,
            'role_name': role_name,
            'full_name': full_name
        }
        return True
    
    def logout(self):
        self.current_user = None
    
    def is_authenticated(self):
        return self.current_user is not None
    
    def get_current_user(self):
        return self.current_user
    
    def has_role(self, role_names):
        if not self.current_user:
            return False
        return self.current_user['role_name'] in role_names

session = Session()