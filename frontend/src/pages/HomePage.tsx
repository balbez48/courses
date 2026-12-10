import './css/course-cards.css'
import './css/search-bar.css'

export function MainPage() {

    const data = [{
        id: 1,
        name: 'Python Programming',
        description: 'This is a sample course.',
        hours: 10,
        max_capacity: 20
    }, {
        id: 2,
        name: 'JavaScript Programming',
        description: 'This is a sample course.',
        hours: 15,
        max_capacity: 25
    }, {
        id: 3,
        name: 'Java Programming',
        description: 'Это поможет убедиться, что текст не выходит за пределы карточки и выглядит аккуратно.',
        hours: 20,
        max_capacity: 30
    }, {
        id: 4,
        name: 'C++ Programming',
        description: 'This is a sample course.',
        hours: 25,
        max_capacity: 35
    }, {
        id: 5,
        name: 'Ruby Programming',
        description: 'This is a sample course.',
        hours: 30,
        max_capacity: 40
    }, {
        id: 6,
        name: 'Go Programming',
        description: 'This is a sample course.',
        hours: 35,
        max_capacity: 45
    }]


    const courseCards = data.map((course) => {
        return (
            <li key={course.id} className="course-card">
                <h2 className='course-name'>{course.name}</h2>
                <p className='course-description'>{course.description}</p>
                <p className='course-hours'>Время на прохождение: {course.hours}</p>
                <p className='course-capacity'>Количество мест: {course.max_capacity}</p>
                <button className="enroll-button">Записаться</button>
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