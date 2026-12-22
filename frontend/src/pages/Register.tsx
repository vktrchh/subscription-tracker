import {useState} from 'react';
import {Container, Paper, Title, TextInput, PasswordInput, Button, Text, Anchor, Stack, Alert} from '@mantine/core';
import {useForm} from '@mantine/form';
import {useNavigate, Link} from 'react-router-dom';
import {useTranslation} from 'react-i18next';
import {apiClient, ApiError} from '../api/client';
import {useAuth} from '../context/AuthContext';

export default function Register() {
    const {t} = useTranslation();
    const navigate = useNavigate();
    const {login} = useAuth();
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);

    const form = useForm({
        initialValues: {email: '', password: '', confirmPassword: ''},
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
        setSubmitting(true);

        let registered = false;

        try {
            await apiClient('/auth/register', {
                method: 'POST',
                body: JSON.stringify({
                    email: values.email,
                    password: values.password,
                    password_confirm: values.confirmPassword,
                }),
            });

            registered = true;

            await login({
                email: values.email,
                password: values.password,
            });

            navigate('/', {replace: true});
        } catch (err) {
            const error = err as ApiError;

            if (registered) {
                setError(
                    'Учётная запись создана. Войдите через форму входа.',
                );
                return;
            }

            if (error.fields) {
                const fieldErrors: Record<string, string> = {};

                for (const [field, messages] of Object.entries(error.fields)) {
                    const name = field === 'password_confirm'
                        ? 'confirmPassword'
                        : field;

                    fieldErrors[name] = messages.join(' ');
                }

                form.setErrors(fieldErrors);
            }

            setError(error.detail || 'Не удалось зарегистрироваться.');
        } finally {
            setSubmitting(false);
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
                        <Button
                            type="submit"
                            fullWidth
                            mt="md"
                            disabled={!form.isValid()}
                            loading={submitting}
                        >
                            {t('auth.register.registerButton')}
                        </Button>
                    </Stack>
                </form>

                <Text ta="center" mt="md" size="sm">
                    {t('auth.register.hasAccount')} <Anchor component={Link}
                                                            to="/login">{t('auth.register.loginLink')}</Anchor>
                </Text>
            </Paper>
        </Container>
    );
}