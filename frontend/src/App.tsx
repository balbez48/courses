import './course-cards.css'

function App() {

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
    description: 'This is a sample course.',
    hours: 20,
    max_capacity: 30
  }, {
    id: 4,
    name: 'C++ Programming',
    description: 'This is a sample course.',
    hours: 25,
    max_capacity: 35
  }]


  const courseElem = data.map((course) => {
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
        <ul className="course-list">
            { courseElem }
        </ul>
    </>
  )
}

export default App