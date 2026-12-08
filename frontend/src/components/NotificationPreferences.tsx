import { useTranslation } from 'react-i18next';
import { apiClient } from '../api/client';
import { USE_MOCKS } from '../api/config';
import { useState, useEffect } from 'react';
import { Switch, Button, Group, Alert, Stack, Loader, Title } from '@mantine/core';

// We define this ourselves because schema.d.ts is empty.
// Adjust 'reminders_enabled' if your team decides to use a different name later.
interface NotificationSettings {
  reminders_enabled: boolean;
}

export function NotificationPreferences() {
  const { t } = useTranslation();
  const [remindersEnabled, setRemindersEnabled] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(!USE_MOCKS);
  const [isSaving, setIsSaving] = useState<boolean>(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);

  // 1. Fetch current settings on load
  useEffect(() => {
    // Фикс (Алиса): без бэка запрос на /me падал, и на экране сразу была ошибка, хотя настройки Шеллера были готовы.
    // Теперь в режиме моков (src/api/config.ts) запросов нет, переключатель просто работает локально.
    if (USE_MOCKS) return;
    const fetchSettings = async () => {
      try {
        // Use the new apiClient! It automatically handles /api/v1, cookies, and errors.
        const data = await apiClient<NotificationSettings>('/me', {
          method: 'GET',
        });
        
        // Assuming the backend returns something like { ..., reminders_enabled: true }
        setRemindersEnabled(data.reminders_enabled || false);
      } catch (error: any) {
        console.error(error);
        // Show the specific error from the backend if it exists
        setMessage({ 
          type: 'error', 
          text: error.detail || t('settings.notifications.loadError') 
        });
      } finally {
        setIsLoading(false);
      }
    };

    fetchSettings();
  }, [t]);

  // 2. Save the setting
  const handleSave = async () => {
    setIsSaving(true);
    setMessage(null);

    try {
      // Use the new apiClient for PUT request
      if (!USE_MOCKS) {
        await apiClient('/settings/notifications', {
          method: 'PUT',
          body: JSON.stringify({ reminders_enabled: remindersEnabled }),
        });
      }

      setMessage({ type: 'success', text: t('settings.notifications.saveSuccess') });
    } catch (error: any) {
      console.error(error);
      setMessage({ 
        type: 'error', 
        text: error.detail || t('settings.notifications.saveError') 
      });
    } finally {
      setIsSaving(false);
    }
  };

  if (isLoading) return <Loader />;

  return (
    <Stack gap="md">
      <Title order={4}>{t('settings.notifications.title')}</Title>
      
      <Switch
        checked={remindersEnabled}
        onChange={(event) => setRemindersEnabled(event.currentTarget.checked)}
        label={t('settings.notifications.toggleLabel')}
        size="md"
      />

      {message && (
        <Alert color={message.type === 'success' ? 'green' : 'red'} title={message.type === 'success' ? t('settings.notifications.alertSuccess') : t('settings.notifications.alertError')}>
          {message.text}
        </Alert>
      )}

      <Group justify="flex-end" mt="md">
        <Button 
          onClick={handleSave} 
          loading={isSaving}
        >
          {t('settings.notifications.saveButton')}
        </Button>
      </Group>
    </Stack>
  );
}