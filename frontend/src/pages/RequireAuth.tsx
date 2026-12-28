import { useEffect, type ReactNode } from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from './auth';

export function RequireAuth({ children }: { children: ReactNode }) {
  const { token, openLogin } = useAuth();

  useEffect(() => {
    if (!token) openLogin();
  }, [token]);

  return token ? <>{children}</> : <Navigate to="/main" replace />;
}