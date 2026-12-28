import './css/sertificate.css'

export function SertificatePage() {

    return (
        <>  
            <form action="" className="check-sertificate">
                <h2 className='head-sertificate'>Проверка подлинности сертификата</h2>
                <div className="check-email">
                    <input type="text" className='field-check-email' placeholder='Код сертификата (certificate_code)'/>
                    <button className='btn-check-email'>Проверить</button>
                </div>
            </form>
        </>
    )

    
}

