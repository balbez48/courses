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
    enrolled: number;
    seats_free: number;
}

export function CatalogPage() {
    const { token } = useAuth();
    const [courses, setCourses] = useState<Course[]>([])
    const [error, setError] = useState('');

    useEffect(() => {
        if (!token) return;

        async function loadCourses() {
            try {
                const data = await api<Course[]> ("/enrollments/full-stats")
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
                <button className="enroll-button">Записаться</button>
            </li>
        )
    })


    return (
        <>  
            <h2 style={popularTitle}>Лучшие курсы</h2>
            <ul className="course-list">
                { courseCards }
            </ul>
        </>
    )

    
}

const popularTitle: React.CSSProperties = {
    fontSize: '40px',
    fontWeight: 'bold',
    color: '#14532D',
    margin: '0 60px 24px 60px',
    lineHeight: 'normal',
};