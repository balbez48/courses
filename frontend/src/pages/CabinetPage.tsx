import { useEffect, useState } from 'react';
import { useAuth } from './auth';
import { api } from './api';
import './css/cabinet/user.css';

interface Profile {
  user_id: number;
  name: string;
  email: string;
  role: string;
}

export function CabinetPage() {
    const { token, logout} = useAuth();
    const [profile, setProfile] = useState<Profile | null>(null);
    const [error, setError] = useState('');

    // useEffect(() => {
    //     async function loadProfile() {
    //     try {
    //         const res = await fetch('/user/me', {
    //         headers: { Authorization: `Bearer ${token}` },
    //         });
    //         if (!res.ok) {
    //         const body = await res.json().catch(() => null);
    //         throw new Error(body?.detail ?? `Ошибка ${res.status}`);
    //         }
    //         setProfile(await res.json());
    //         setError('');
    //     } catch (e) {
    //         setError((e as Error).message);
    //     }
    //     }
    //     loadProfile();
    // }, [token]);

    useEffect(() => {
        if (!token) return;

        async function loadProfile() {
            try {
                const data = await api<Profile> ("/user/me")
                setProfile(data);
                setError('');  
            } catch (e) { 
                setError((e as Error).message) 
            } 
        }

        loadProfile();
        
    }, [token])

    

    

    if (error) return <p style={{ color: 'red' }}>{error}</p>;
    if (!profile) return <p>Загрузка...</p>;

    return (
        <>  
            <div className="cabinet-page">
                <div className='profile'>
                    <h2 className='profile-name'>{profile.name}</h2>
                    <p className='profile-email'>Email: {profile.email}</p>
                    <p className='profile-role'>Роль: {profile.role}</p>
                    <button className='profile-button' onClick={logout}>Выйти из аккаунта</button>
                </div>

                <div className="my-courses">
                    <h3 className='title-my-courses'>Список моих курсов</h3>
                </div>
            </div>
        </>
    );
}