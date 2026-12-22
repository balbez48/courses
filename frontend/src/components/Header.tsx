import { Link } from 'react-router-dom';
import { useAuth } from '../pages/auth';
import './css/header.css'

export function Header() {
  const { token, role, openLogin, logout} = useAuth();

  return (
    <header className='main-header'>
        <h1 className='text-logo'>Квалификация+</h1>
    
        <nav className='nav-bar'>
            <Link to="/main">Главная</Link>
            <Link to="/catalog">Каталог</Link>
            {token && <Link to="/sertificate">Проверка сертификата</Link>}
            {(role === 'TEACHER' || role === 'ADMIN') && <Link to="/manage">Управление курсами</Link>}
            {role === 'ADMIN' && <Link to="/admin">Журнал администратора</Link>}
        </nav>

        {/* {token
            ? <button className='header-button' onClick={logout}>Выйти ({role})</button>
            : <button className='header-button' onClick={openLogin}>Войти</button>} */}

        {token
            ? <button className='header-button'><Link to="/cabinet">Личный кабинет ({role})</Link></button>
            : <button className='header-button' onClick={openLogin}>Войти</button>}

        <button onClick={() => window.dispatchEvent(new Event('auth:expired'))}>
          Тест выхода
        </button>
    </header>
  );
}
