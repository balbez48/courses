import './css/course-cards.css'
import './css/search-bar.css'

export function SertificatePage() {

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
            <h2 style={popularTitle}>Проверка сертификата</h2>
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