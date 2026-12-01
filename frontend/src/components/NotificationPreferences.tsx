import { useState, useEffect } from 'react';
import { Switch, Button, Group, Text, Alert, Stack, Loader, Paper, Title } from '@mantine/core';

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
        // The HLD says GET /me returns user settings
        const response = await fetch('/api/v1/me', {
          method: 'GET',
          credentials: 'include', // Required for session cookies (HLD 6.1)
        });
        
        if (!response.ok) throw new Error('Failed to load');
        
        const data = await response.json();
        
        // Assuming the backend returns something like { ..., reminders_enabled: true }
        // Fallback to false if it's not set
        setRemindersEnabled(data.reminders_enabled || false);
      } catch (error) {
        console.error(error);
        setMessage({ type: 'error', text: 'Could not load current settings.' });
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
      // HLD 6.2 says PUT /api/v1/settings/notifications
      const response = await fetch('/api/v1/settings/notifications', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          // Note: If your backend needs a CSRF token, you'll need to add 'X-CSRFToken' here later.
        },
        credentials: 'include',
        body: JSON.stringify({ reminders_enabled: remindersEnabled }),
      });

      if (!response.ok) {
        throw new Error('Failed to save');
      }

      setMessage({ type: 'success', text: 'Preferences saved successfully!' });
    } catch (error) {
      console.error(error);
      setMessage({ type: 'error', text: 'Failed to save preferences. Please try again.' });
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