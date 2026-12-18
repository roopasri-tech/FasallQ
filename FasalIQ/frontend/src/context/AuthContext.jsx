import { createContext, useContext, useEffect, useState } from 'react';
import { authService } from '../services/authService';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('fasaliq_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem('fasaliq_token'));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('fasaliq_token')));

  const saveSession = (accessToken, userData) => {
    localStorage.setItem('fasaliq_token', accessToken);
    localStorage.setItem('fasaliq_user', JSON.stringify(userData));
    setToken(accessToken);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('fasaliq_token');
    localStorage.removeItem('fasaliq_user');
    setToken(null);
    setUser(null);
  };

  useEffect(() => {
    const handleUnauthorized = () => logout();
    window.addEventListener('fasaliq:unauthorized', handleUnauthorized);
    return () => window.removeEventListener('fasaliq:unauthorized', handleUnauthorized);
  }, []);

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }
    let mounted = true;
    authService
      .getMe()
      .then((me) => {
        if (mounted) {
          setUser(me);
          localStorage.setItem('fasaliq_user', JSON.stringify(me));
        }
      })
      .catch(() => {
        if (mounted) logout();
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [token]);

  const register = async (payload) => {
    const res = await authService.register(payload);
    saveSession(res.access_token, res.user);
    return res.user;
  };

  const login = async (payload) => {
    const res = await authService.login(payload);
    saveSession(res.access_token, res.user);
    return res.user;
  };

  const adminLogin = async (payload) => {
    const res = await authService.adminLogin(payload);
    saveSession(res.access_token, res.user);
    return res.user;
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(user && token),
        isAdmin: user?.role === 'admin',
        register,
        login,
        adminLogin,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
