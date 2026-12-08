import { useState } from 'react';
import { Container, Paper, Title, TextInput, PasswordInput, Button, Text, Anchor, Stack, Alert } from '@mantine/core';
import { useForm } from '@mantine/form';
import { useNavigate, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { apiClient } from '../api/client';
import { USE_MOCKS } from '../api/config';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { login } = useAuth();
  const [error, setError] = useState<string | null>(null);

  const form = useForm({
    initialValues: { email: '', password: '' },
    validate: {
      email: (value) => (/^\S+@\S+$/.test(value) ? null : 'Некорректный email'),
      password: (value) => (value.length < 1 ? 'Введите пароль' : null),
    },
  });

  const handleSubmit = async (values: typeof form.values) => {
    setError(null);
    try {
      if (USE_MOCKS) {
        // Пока бэк не готов, вход притворный (как и было у Шеллера): любой email и пароль подходят.
        await new Promise((resolve) => setTimeout(resolve, 500));
        login({ id: '1', email: values.email, base_currency: 'RUB' });
      } else {
        // Настоящий вход (хлд, п. 6.2): POST /auth/login ставит сессию, потом берём пользователя из GET /me.
        // моментик: форму ответа /me я не знаю (в схеме пусто), беру поля id, email, base_currency как в AuthContext.
        await apiClient('/auth/login', { method: 'POST', body: JSON.stringify(values) });
        login(await apiClient<Parameters<typeof login>[0]>('/me'));
      }
      navigate('/'); // Redirect to dashboard
    } catch (err) {
      setError(t('auth.login.invalidCredentials'));
    }
  };

  return (
    <Container size="xs" py="xl" mt="10vh">
      <Paper shadow="md" p="xl" radius="md" withBorder>
        <Title order={2} ta="center" mb="lg">{t('auth.login.title')}</Title>
        
        {error && <Alert color="red" mb="md">{error}</Alert>}

        <form onSubmit={form.onSubmit(handleSubmit)}>
          <Stack>
            <TextInput
              withAsterisk
              label={t('auth.login.emailLabel')}
              placeholder="you@example.com"
              {...form.getInputProps('email')}
            />
            <PasswordInput
              withAsterisk
              label={t('auth.login.passwordLabel')}
              {...form.getInputProps('password')}
            />
            <Button type="submit" fullWidth mt="md">
              {t('auth.login.loginButton')}
            </Button>
          </Stack>
        </form>

        <Text ta="center" mt="md" size="sm">
          {t('auth.login.noAccount')} <Anchor component={Link} to="/register">{t('auth.login.registerLink')}</Anchor>
        </Text>
      </Paper>
    </Container>
  );
}