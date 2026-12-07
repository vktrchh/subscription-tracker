import { Modal, TextInput, NumberInput, Select, Button, Group } from '@mantine/core';
import { useForm } from '@mantine/form';
import { useTranslation } from 'react-i18next';
import { Subscription, Periodicity, SubscriptionStatus } from '../api/types';

interface Props {
  opened: boolean;
  onClose: () => void;
  onSubmit: (values: Partial<Subscription>) => void;
  initialValues?: Subscription; // If provided, we are editing
}

export function SubscriptionForm({ opened, onClose, onSubmit, initialValues }: Props) {
  const { t } = useTranslation();

  const form = useForm({
    initialValues: initialValues || {
      name: '',
      cost: '',
      currency: 'USD',
      periodicity: 'MONTH' as Periodicity,
      status: 'ACTIVE' as SubscriptionStatus,
    },
    validate: {
      name: (value) => (value.length < 2 ? t('subscriptions.form.validation.nameMin') : null),
      cost: (value) => (!value || Number(value) <= 0 ? t('subscriptions.form.validation.costPositive') : null),
      currency: (value) => (!value ? t('subscriptions.form.validation.currencyReq') : null),
      periodicity: (value) => (!value ? t('subscriptions.form.validation.periodicityReq') : null),
    },
  });

  const handleSubmit = (values: typeof form.values) => {
    onSubmit(values);
    form.reset();
    onClose();
  };

  return (
    <Modal 
      opened={opened} 
      onClose={onClose} 
      title={initialValues ? t('subscriptions.form.editTitle') : t('subscriptions.form.addTitle')}
      centered
    >
      <form onSubmit={form.onSubmit(handleSubmit)}>
        <TextInput
          withAsterisk
          label={t('subscriptions.form.nameLabel')}
          placeholder={t('subscriptions.form.namePlaceholder')}
          {...form.getInputProps('name')}
          mb="sm"
        />
        
        <Group grow mb="sm">
          <NumberInput
            withAsterisk
            label={t('subscriptions.form.costLabel')}
            placeholder="0.00"
            decimalScale={2}
            fixedDecimalScale
            {...form.getInputProps('cost')}
          />
          <Select
            withAsterisk
            label={t('subscriptions.form.currencyLabel')}
            data={['USD', 'EUR', 'RUB']}
            {...form.getInputProps('currency')}
          />
        </Group>

        <Select
          withAsterisk
          label={t('subscriptions.form.periodicityLabel')}
          data={[
            { value: 'WEEK', label: t('subscriptions.periodicity.WEEK') },
            { value: 'MONTH', label: t('subscriptions.periodicity.MONTH') },
            { value: 'QUARTER', label: t('subscriptions.periodicity.QUARTER') },
            { value: 'YEAR', label: t('subscriptions.periodicity.YEAR') },
            { value: 'CUSTOM', label: t('subscriptions.periodicity.CUSTOM') },
          ]}
          {...form.getInputProps('periodicity')}
          mb="xl"
        />

        <Group justify="flex-end">
          <Button variant="default" onClick={onClose}>
            {t('subscriptions.actions.cancel')}
          </Button>
          <Button type="submit" disabled={!form.isValid()}>
            {t('subscriptions.actions.save')}
          </Button>
        </Group>
      </form>
    </Modal>
  );
}