

import { useParams } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { useAuth } from './auth';
import { api } from './api';

import './css/course/lessons.css'

interface Course {
    id: number;
    name_course: string;
    description: string,
    hours: number;
    creator: string;
    max_capacity: number;
}

interface Lesson {
    lesson_id: number;
    course_id: number;
    order_num: number;
    title: string;
    resource: string;
    homework: string;
}

export function CoursePage() {
    const { courseId } = useParams();
    const { token } = useAuth();
    const [course, setCourse] = useState<Course | null>(null);
    const [lessons, setLessons] = useState<Lesson[]>([]);
    const [error, setError] = useState('');
    // const [message, setMessage] = useState('');

    useEffect(() => {
        if (!token || !courseId) return;

        async function loadCourse() {
            try {
                const data = await api<Course> (`/api/course/${courseId}`)
                setCourse(data);
                setError('');  
            } catch (e) { 
                setError((e as Error).message) 
            } 
        }

        loadCourse();
            
    }, [token, courseId])

    useEffect(() => {
        if (!token || !courseId) return;

        async function loadLessons() {
            try {
                const data = await api<Lesson[]> (`/api/course/lessons/${courseId}`)
                setLessons(data);
                setError('');  
            } catch (e) { 
                setError((e as Error).message) 
            } 
        }

        loadLessons();
            
    }, [token, courseId])


    const isAuthenticated = true; // замените на состояние вашей авторизации
    const enrolledCount = 5;       // количество записанных, получите из API

    if (error) return <p>Ошибка: {error}</p>;
    if (!token) return <p>Войдите, чтобы увидеть курс</p>;
    if (!course) return <p>Загрузка...</p>;

    const isFull = enrolledCount >= course.max_capacity;
    const buttonState = !isAuthenticated
        ? 'signin'
        : isFull
            ? 'full'
            : 'default';

    const buttonLabels = {
        signin: 'Войти для записи',
        full: 'Набор закрыт',
        default: 'Записаться на курс',
    };

    const courseLessons = lessons.map((lesson) => {
        return (
            <li className="lesson-card" key={lesson.lesson_id}>
                <details>
                    <summary className="lesson-title">
                        <span>{lesson.order_num}. </span>{lesson.title}
                    </summary>
                    
                    <a href={lesson.resource} target="_blank" rel="noopener noreferrer" className="lesson-resource">
                        {lesson.resource}
                    </a>
                    <p className="lesson-homework">{lesson.homework}</p>
                </details>
            </li>
        )
    })


    return (
        <>
            <div className="course-page">    
                <div className="course-content">   
                    <div className="course-title">
                        <h1 className="course-title-text">{course.name_course}</h1>
                        <h3 className="course-title-description">{course.description}</h3>
                    </div>

                    <div className="block-of-lessons">
                        <h3 className="lessons-title">Программа курса</h3>
                        <ul className="lessons-list">
                            { courseLessons }
                        </ul>
                    </div>
                </div>

                <div className="course-info">
                    <p className="hours-description">Объём: {course.hours} академических часов</p>
                    <p className="name-description">Преподаватель: {course.creator}</p>
                    <div className="course-bottom">  
                        <p className="capacity-description">Свободно {4} мест из {course.max_capacity}</p>
                        <div className='line-progess'>
                            <div className='progress-bar' style={{ width: `${(enrolledCount / course.max_capacity) * 100}%` }}></div>
                        </div>
                        <button className={`enroll-button ${buttonState}`} disabled={buttonState === 'full'}>
                            {buttonLabels[buttonState]}
                        </button>
                        {/* доп тег default - запись на курс, signin - вход, full - полный курс */}
                    </div>
                </div>
            </div>
        </>
    )
}
