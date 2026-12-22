const BASE_URL = '/api/v1';

// Helper to get the CSRF token from cookies (Standard Django implementation)
function getCookie(name: string) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

let csrfRequest: Promise<void> | null = null;

async function getCsrfToken(): Promise<string> {
    const existingToken = getCookie('csrftoken');

    if (existingToken) {
        return existingToken;
    }

    if (!csrfRequest) {
        csrfRequest = (async () => {
            const response = await fetch(`${BASE_URL}/auth/csrf`, {
                credentials: 'include',
            });

            if (!response.ok) {
                throw {
                    status: response.status,
                    detail: 'Не удалось получить CSRF-токен.',
                };
            }
        })().finally(() => {
            csrfRequest = null;
        });
    }

    await csrfRequest;

    const token = getCookie('csrftoken');

    if (!token) {
        throw {
            status: 403,
            detail: 'Не удалось получить CSRF-cookie.',
        };
    }

    return token;
}

// Generic API error type based on HLD 6.1
export interface ApiError {
    status: number;
    code?: string;
    detail: string;
    fields?: Record<string, string[]>;
}

export async function apiClient<T>(
    endpoint: string,
    options: RequestInit = {}
): Promise<T> {
    const url = `${BASE_URL}${endpoint}`;

    const headers = new Headers(options.headers || {});

    // Set default content type if not set (and not FormData)
    if (!headers.has('Content-Type') && !(options.body instanceof FormData)) {
        headers.set('Content-Type', 'application/json');
    }

    // Add CSRF token for modifying requests
    const method = options.method?.toUpperCase() || 'GET';
    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
        headers.set('X-CSRFToken', await getCsrfToken());
    }

    const config: RequestInit = {
        ...options,
        headers,
        credentials: 'include', // Required for session cookies
    };

    const response = await fetch(url, config);

    if (!response.ok) {
        let errorData: ApiError = {
            status: response.status,
            detail: 'Не удалось выполнить запрос.'
        };

        try {
            const parsed = await response.json();
            errorData = {
                status: response.status,
                ...parsed
            };
        } catch {
            // If response is not JSON, keep default error
        }
        if (response.status === 401 && !endpoint.startsWith('/auth/')) {
            window.dispatchEvent(new Event('auth:unauthorized'));
        }

        throw errorData;
    }

    // Handle 204 No Content (like DELETE operations)
    if (response.status === 204) {
        return null as T;
    }

    return response.json();
}