import { Link } from 'react-router-dom';

import { useEffect, useState } from 'react';
import { useAuth } from './auth';
import { api } from './api';

import './css/course-cards.css'
import './css/search-bar.css'

interface Course {
    id: number;
    name_course: string;
    description: string,
    hours: number;
    creator: string;
    max_capacity: number;
}


export function MainPage() {
    const { token } = useAuth();
    const [courses, setCourses] = useState<Course[]>([])
    const [error, setError] = useState('');

    useEffect(() => {
        if (!token) return;

        async function loadCourses() {
            try {
                const data = await api<Course[]> ("/courses")
                setCourses(data);
                setError('');  
            } catch (e) { 
                setError((e as Error).message) 
            } 
        }

        loadCourses();
        
    }, [token])

    if (error) return <p style={{ color: 'red' }}>{error}</p>; 

    const courseCards = courses.map((course) => {
        return (
            <li key={course.id} className="course-card">
                <h2 className='course-name'>{course.name_course}</h2>
                <p className='course-description'>{course.description}</p>
                <p className='course-hours'>Время на прохождение: {course.hours}</p>
                <p className='course-capacity'>Количество мест: {course.max_capacity}</p>

                <Link to={`/course/${course.id}`} className="enroll-button-link">
                    <button className="enroll-button">Записаться</button>
                </Link >
            </li>
        )
    })


    return (
        <>
            <header className="header"></header>
            <div className="search-bar">
                <h1 className="search-bar-title">Повышайте квалификацию онлайн</h1>
                <h3 className="search-bar-description">Найдите программу и учитесь в удобном темпе.</h3>
                <input type="text" placeholder="Поиск курсов по названию" className="search-input" />
            </div>

            <div className="title-container">
                <h2 className="popular-courses-title">Популярные курсы</h2>
            </div>



            <ul className="course-list">
                { courseCards }
            </ul>
        </>
    )
}