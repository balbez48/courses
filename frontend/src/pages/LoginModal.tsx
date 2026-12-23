import { useState, type FormEvent } from 'react';
import { useAuth } from './auth';

import "./css/modal.css"

export function LoginModal() {
  const { isLoginOpen, closeLogin, login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  if (!isLoginOpen) return null;          // окно закрыто: ничего не рисуем

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    try {
      await login(email.trim().toLowerCase(), password);
      setEmail('');
      setPassword('');
      setError('');
    } catch (err) {
      setError((err as Error).message);
    }
  }

  return (
    <div style={overlay} onClick={closeLogin}>
      {/* stopPropagation: клик внутри окна не должен закрывать его */}
      <form className="form-modal" onClick={(e) => e.stopPropagation()} onSubmit={handleSubmit}>
        <h2 className="head-modal">Вход в аккаунт</h2>
        <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Пароль" />
        <button type="submit">Войти</button>
        {error && <p style={{ color: 'red' }}>{error}</p>}
      </form>
    </div>
  );
}

const overlay: React.CSSProperties = {
  position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)',
  display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
};