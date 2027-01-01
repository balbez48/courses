import { useEffect, useState } from 'react';
import { useAuth } from './auth';
import { api } from './api';
import './css/cabinet/user.css';
import './css/buttons.css'
import './css/cabinet/profile.css';

interface Profile {
    user_id: number;
    name: string;
    email: string;
    role: string;
}

interface Course {
    enrollment_id: number,
    course_id: number;
    name: string;
    progress: number | null;
    status: string;
}


export function CabinetPage() {
    const { token, logout } = useAuth();
    const [profile, setProfile] = useState<Profile | null>(null);
    const [courses, setCourses] = useState<Course[]>([])
    const [error, setError] = useState('');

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

    useEffect(() => {
        if (!token) return;

        async function loadCourses() {
            try {
                const data = await api<Course[]> ("/enrollments/my")
                setCourses(data);
                setError('');  
            } catch (e) { 
                setError((e as Error).message) 
            } 
        }

        loadCourses();
        
    }, [token])

    const dataCourses = courses.map((course) => (
        <li key={course.enrollment_id} className="course-card">
            <h2 className="course-name">{course.name ?? 'Курс удалён'}</h2>
            <p>Статус: {course.status}</p>
            <p>Прогресс: {course.progress ?? 0}%</p>
        </li>
    ));

    

    

    if (error) return <p style={{ color: 'red' }}>{error}</p>;
    if (!profile) return <p>Загрузка...</p>;

    return (
        <>  
            <div className="cabinet-page">
                <div className='profile'>
                    <h2 className='profile-name'>{profile.name}</h2>
                    <p className='profile-email'>Email: {profile.email}</p>
                    <p className='profile-role'>Роль: {profile.role}</p>
                    <button className='profile-button button' onClick={logout}>Выйти из аккаунта</button>
                </div>

                <div className="my-courses">
                    <h3 className='title-my-courses'>Список моих курсов</h3>
                    <ul className="list-courses">
                        { dataCourses }
                    </ul>
                    
                </div>
            </div>
        </>
    );
}