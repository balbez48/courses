import './css/course/lessons.css'

export function CoursePage() {

    const dataCourse = {
        id: 1,
        name: 'Python Programming',
        description: 'Вставь сюда красивое описание курса, чтобы оно выглядело аккуратно и не выходило за пределы карточки.',
        hours: 10,
        creator: 'Иван Иванов',
        max_capacity: 20
    }

    const dataLessons = [{
        lesson_id: 1,
        course_id: 1,
        order_num: 1,
        title: 'Введение в Python',
        resource: 'https://www.python.org/',
        homework: 'Create a simple Python program that prints "Hello, World!" to the console.'

    }, {
        lesson_id: 2,
        course_id: 1,
        order_num: 2,
        title: 'Переменные и типы данных',
        resource: 'https://docs.python.org/3/tutorial/introduction.html',
        homework: 'Write a Python program that demonstrates the use of different data types.'
    }, {
        lesson_id: 3,
        course_id: 1,
        order_num: 3,
        title: 'Условные операторы',
        resource: 'https://docs.python.org/3/tutorial/introduction.html',
        homework: 'Write a Python program that demonstrates the use of conditional statements.'
    }]


    const isAuthenticated = true; // замените на состояние вашей авторизации
    const enrolledCount = 5;       // количество записанных, получите из API

    const isFull = enrolledCount >= dataCourse.max_capacity;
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

    const courseLessons = dataLessons.map((lesson) => {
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
                        <h1 className="course-title-text">{dataCourse.name}</h1>
                        <h3 className="course-title-description">{dataCourse.description}</h3>
                    </div>

                    <div className="block-of-lessons">
                        <h3 className="lessons-title">Программа курса</h3>
                        <ul className="lessons-list">
                            { courseLessons }
                        </ul>
                    </div>
                </div>

                <div className="course-info">
                    <p className="hours-description">Объём: {dataCourse.hours} академических часов</p>
                    <p className="name-description">Преподаватель: {dataCourse.creator}</p>
                    <div className="course-bottom">  
                        <p className="capacity-description">Свободно {4} мест из {dataCourse.max_capacity}</p>
                        <div className='line-progess'>
                            <div className='progress-bar' style={{ width: `${(enrolledCount / dataCourse.max_capacity) * 100}%` }}></div>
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

// CREATE TABLE IF NOT EXISTS courses (
//     id SERIAL PRIMARY KEY,
//     name_course VARCHAR(255) NOT NULL,
//     description TEXT,
//     hours INTEGER NOT NULL,
//     creator VARCHAR(128) NOT NULL,
//     max_capacity INTEGER NOT NULL CHECK (max_capacity > 0 AND max_capacity < 51)
// );

// CREATE TABLE IF NOT EXISTS course_lesson (
//     lesson_id SERIAL PRIMARY KEY,
//     course_id INTEGER NOT NULL REFERENCES courses (id) ON DELETE CASCADE,
//     order_num INTEGER NOT NULL,
//     title VARCHAR(255) NOT NULL,
//     resource TEXT,
//     homework TEXT
// );

// -- Создаем индекс
// CREATE INDEX IF NOT EXISTS idx_course_lesson_course ON course_lesson (course_id, order_num);