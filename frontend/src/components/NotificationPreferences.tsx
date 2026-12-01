import { apiClient } from '../api/client';
import { useState, useEffect } from 'react';
import { Switch, Button, Group, Alert, Stack, Loader, Title } from '@mantine/core';

// We define this ourselves because schema.d.ts is empty.
// Adjust 'reminders_enabled' if your team decides to use a different name later.
interface NotificationSettings {
  reminders_enabled: boolean;
}

export function NotificationPreferences() {
  const [remindersEnabled, setRemindersEnabled] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isSaving, setIsSaving] = useState<boolean>(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);

  // 1. Fetch current settings on load
  useEffect(() => {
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
          text: error.detail || 'Could not load current settings.' 
        });
      } finally {
        setIsLoading(false);
      }
    };

    fetchSettings();
  }, []);

  // 2. Save the setting
  const handleSave = async () => {
    setIsSaving(true);
    setMessage(null);

    try {
      // Use the new apiClient for PUT request
      await apiClient('/settings/notifications', {
        method: 'PUT',
        body: JSON.stringify({ reminders_enabled: remindersEnabled }),
      });

      setMessage({ type: 'success', text: 'Preferences saved successfully!' });
    } catch (error: any) {
      console.error(error);
      setMessage({ 
        type: 'error', 
        text: error.detail || 'Failed to save preferences. Please try again.' 
      });
    } finally {
      setIsSaving(false);
    }
  };

  if (isLoading) return <Loader />;

  return (
    <Stack spacing="md">
      <Title order={4}>Notification Preferences</Title>
      
      <Switch
        checked={remindersEnabled}
        onChange={(event) => setRemindersEnabled(event.currentTarget.checked)}
        label="Remind me about upcoming charges"
        size="md"
      />

      {message && (
        <Alert color={message.type === 'success' ? 'green' : 'red'} title={message.type === 'success' ? 'Success' : 'Error'}>
          {message.text}
        </Alert>
      )}

      <Group justify="flex-end" mt="md">
        <Button 
          onClick={handleSave} 
          loading={isSaving}
        >
          Save Changes
        </Button>
      </Group>
    </Stack>
  );
}