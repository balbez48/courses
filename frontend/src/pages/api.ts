interface ApiOptions {
  skipAuthReset?: boolean;
}

export async function api<T>(path: string, options: RequestInit = {},
  { skipAuthReset = false }: ApiOptions = {},
): Promise<T> {
  const token = localStorage.getItem('token');

  let res: Response;
  try {
    res = await fetch(path, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(token && { Authorization: `Bearer ${token}` }),
        ...options.headers,
      },
    });
  } catch {
    throw new Error('Нет связи с сервером');
  }

  if (res.status === 401 && !skipAuthReset) {
    console.log('api: 401, отправляю auth:expired');
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    window.dispatchEvent(new Event('auth:expired')); // создали событие авторизация(токен):истекла
    throw new Error('Сессия истекла, войдите заново');
  }

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? `Ошибка ${res.status}`);
  }

  return res.json();
}