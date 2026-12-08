import { useState } from 'react';
import { Container, Paper, Title, TextInput, PasswordInput, Button, Text, Anchor, Stack, Alert } from '@mantine/core';
import { useForm } from '@mantine/form';
import { useNavigate, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { apiClient } from '../api/client';
import { USE_MOCKS } from '../api/config';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { login } = useAuth();
  const [error, setError] = useState<string | null>(null);

  const form = useForm({
    initialValues: { email: '', password: '', confirmPassword: '' },
    validate: {
      email: (value) => (/^\S+@\S+$/.test(value) ? null : 'Некорректный email'),
      password: (value) => {
        if (value.length < 8 || value.length > 30) return t('auth.register.passwordRules');
        if (!/^[a-zA-Z0-9]+$/.test(value)) return t('auth.register.passwordRules');
        return null;
      },
      confirmPassword: (value, values) => 
        value !== values.password ? t('auth.register.passwordMismatch') : null,
    },
  });

  const handleSubmit = async (values: typeof form.values) => {
    setError(null);
    try {
      if (USE_MOCKS) {
        // Пока бэк не готов, регистрация притворная (как и было у Шеллера).
        await new Promise((resolve) => setTimeout(resolve, 500));
        login({ id: '2', email: values.email, base_currency: 'RUB' });
      } else {
        // Настоящая регистрация (хлд, п. 6.2): POST /auth/register, потом входим и берём пользователя из GET /me.
        // моментик: не знаю, ставит ли register сессию сразу или надо отдельно логиниться. Сделала вход отдельным запросом,
        // лишний запрос не страшен. Если бэк вернёт «email занят», показываем общий текст ошибки.
        const { email, password } = values;
        await apiClient('/auth/register', { method: 'POST', body: JSON.stringify({ email, password }) });
        await apiClient('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
        login(await apiClient<Parameters<typeof login>[0]>('/me'));
      }
      navigate('/');
    } catch (err) {
      setError(t('auth.register.emailTaken'));
    }
  };

  return (
    <Container size="xs" py="xl" mt="5vh">
      <Paper shadow="md" p="xl" radius="md" withBorder>
        <Title order={2} ta="center" mb="lg">{t('auth.register.title')}</Title>
        
        {error && <Alert color="red" mb="md">{error}</Alert>}

        <form onSubmit={form.onSubmit(handleSubmit)}>
          <Stack>
            <TextInput
              withAsterisk
              label={t('auth.register.emailLabel')}
              placeholder="you@example.com"
              {...form.getInputProps('email')}
            />
            <PasswordInput
              withAsterisk
              label={t('auth.register.passwordLabel')}
              description={t('auth.register.passwordRules')}
              {...form.getInputProps('password')}
            />
            <PasswordInput
              withAsterisk
              label={t('auth.register.confirmPasswordLabel')}
              {...form.getInputProps('confirmPassword')}
            />
            <Button type="submit" fullWidth mt="md" disabled={!form.isValid()}>
              {t('auth.register.registerButton')}
            </Button>
          </Stack>
        </form>

        <Text ta="center" mt="md" size="sm">
          {t('auth.register.hasAccount')} <Anchor component={Link} to="/login">{t('auth.register.loginLink')}</Anchor>
        </Text>
      </Paper>
    </Container>
  );
}