import {
  createContext,
  useContext,
  useEffect,
  useState,
  ReactNode,
} from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { notifications } from '@mantine/notifications';
import { apiClient, ApiError } from '../api/client';

interface UserResponse {
  id: number;
  email: string;
  base_currency: string;
  monthly_limit: string | null;
}

interface User {
  id: string;
  email: string;
  base_currency: string;
  monthly_limit: string | null;
}

interface Credentials {
  email: string;
  password: string;
}

interface AuthContextType {
  user: User | null;
  login: (credentials: Credentials) => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
  isLoading: boolean;
  restoreError: string | null;
}

const AuthContext =
  createContext<AuthContextType | undefined>(undefined);

function normalizeUser(data: UserResponse): User {
  return {
    ...data,
    id: String(data.id),
  };
}

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const queryClient = useQueryClient();

  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [restoreError, setRestoreError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    const restoreSession = async () => {
      try {
        const data = await apiClient<UserResponse>('/me', {
          signal: controller.signal,
        });

        if (!controller.signal.aborted) {
          setUser(normalizeUser(data));
        }
      } catch (error) {
        if (controller.signal.aborted) return;

        if ((error as ApiError).status === 401) {
          setUser(null);
        } else {
          setRestoreError(
            'Не удалось проверить сессию. Попробуйте ещё раз.',
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      }
    };

    const handleUnauthorized = () => {
      queryClient.clear();
      setUser(null);
    };

    window.addEventListener(
      'auth:unauthorized',
      handleUnauthorized,
    );

    void restoreSession();

    return () => {
      controller.abort();

      window.removeEventListener(
        'auth:unauthorized',
        handleUnauthorized,
      );
    };
  }, [queryClient]);

  const login = async (credentials: Credentials) => {
    const data = await apiClient<UserResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });

    queryClient.clear();
    setUser(normalizeUser(data));
    setRestoreError(null);
  };

  const logout = async () => {
    try {
      await apiClient('/auth/logout', {
        method: 'POST',
      });
    } catch (error) {
      if ((error as ApiError).status !== 401) {
        notifications.show({
          color: 'red',
          title: 'Ошибка',
          message:
            (error as ApiError).detail ||
            'Не удалось завершить сеанс.',
        });

        return;
      }
    }

    queryClient.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        login,
        logout,
        isAuthenticated: !!user,
        isLoading,
        restoreError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (context === undefined) {
    throw new Error(
      'useAuth must be used within an AuthProvider',
    );
  }

  return context;
}