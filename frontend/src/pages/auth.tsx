import { createContext, useContext, useState, type ReactNode } from 'react';
import { useEffect } from 'react';
import { api } from './api'

interface AuthState {
  token: string | null;
  role: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  isLoginOpen: boolean;
  openLogin: () => void;
  closeLogin: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  // начальное значение из localStorage: после перезагрузки вход не слетает
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [role, setRole] = useState<string | null>(localStorage.getItem('role'));
  const [isLoginOpen, setLoginOpen] = useState(false);

  async function login(email: string, password: string) {
    const data = await api<{ token: string; role: string }>('/user/login', {
      method: "POST",
      body: JSON.stringify({ email, password }), 
    }, { skipAuthReset: true} );
    localStorage.setItem('token', data.token);
    localStorage.setItem('role', data.role);
    setToken(data.token);
    setRole(data.role);
    setLoginOpen(false); 
  }

  function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    setToken(null);
    setRole(null);
  }

  //При загрузке странице делаем запрос, чтобы убедиться в токене
  useEffect(() => {
    if (token) api('/user/me').catch(() => {});
  }, []);

  useEffect(() => {
    console.log('AuthProvider: слушатель повешен');
    function onExpired() {
      console.log('AuthProvider: onExpired сработал');
      setToken(null);
      setRole(null);
      setLoginOpen(true);
    }
    window.addEventListener('auth:expired', onExpired);
    return () => window.removeEventListener('auth:expired', onExpired);
  }, []);

  return (
    <AuthContext.Provider value={{ 
        token, role, login, logout,
        isLoginOpen,
        openLogin: () => setLoginOpen(true),
        closeLogin: () => setLoginOpen(false), }}>
      {children}
    </AuthContext.Provider>
  );

  
}



// хук, которым страницы читают состояние
export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth нужно вызывать внутри AuthProvider');
  return ctx;
}