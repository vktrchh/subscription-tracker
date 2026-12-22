import {useState} from 'react';
import {Container, Paper, Title, TextInput, PasswordInput, Button, Text, Anchor, Stack, Alert} from '@mantine/core';
import {useForm} from '@mantine/form';
import {useNavigate, Link} from 'react-router-dom';
import {useTranslation} from 'react-i18next';
import {useAuth} from '../context/AuthContext';
import type {ApiError} from '../api/client';

export default function Login() {
    const {t} = useTranslation();
    const navigate = useNavigate();
    const {login} = useAuth();
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);

    const form = useForm({
        initialValues: {email: '', password: ''},
        validate: {
            email: (value) => (/^\S+@\S+$/.test(value) ? null : 'Некорректный email'),
            password: (value) => (value.length < 1 ? 'Введите пароль' : null),
        },
    });

    const handleSubmit = async (values: typeof form.values) => {
        setError(null);
        setSubmitting(true);

        try {
            await login(values);
            navigate('/', {replace: true});
        } catch (err) {
            const error = err as ApiError;

            setError(
                error.status === 401
                    ? 'Неверный e-mail или пароль'
                    : error.detail || 'Не удалось выполнить вход.',
            );
        } finally {
            setSubmitting(false);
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
                        <Button type="submit" fullWidth mt="md" loading={submitting}>
                            {t('auth.login.loginButton')}
                        </Button>
                    </Stack>
                </form>

                <Text ta="center" mt="md" size="sm">
                    {t('auth.login.noAccount')} <Anchor component={Link}
                                                        to="/register">{t('auth.login.registerLink')}</Anchor>
                </Text>
            </Paper>
        </Container>
    );
}