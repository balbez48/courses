export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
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

  if (res.status === 401) {
    localStorage.removeItem('token');           // токен просрочен или неверный
    throw new Error('Войдите заново');
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? `Ошибка ${res.status}`);
  }
  return res.json();
}