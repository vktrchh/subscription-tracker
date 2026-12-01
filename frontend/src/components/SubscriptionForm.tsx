import { Modal, TextInput, NumberInput, Select, Button, Group } from '@mantine/core';
import { useForm } from '@mantine/form';
import { Subscription, Periodicity } from '../api/types';

interface Props {
  opened: boolean;
  onClose: () => void;
  onSubmit: (values: Partial<Subscription>) => void;
  initialValues?: Subscription; // If provided, we are editing
}

export function SubscriptionForm({ opened, onClose, onSubmit, initialValues }: Props) {
  const form = useForm({
    initialValues: initialValues || {
      name: '',
      cost: '',
      currency: 'USD',
      periodicity: 'MONTH' as Periodicity,
      status: 'ACTIVE',
    },
    validate: {
      name: (value) => (value.length < 2 ? 'Name must have at least 2 letters' : null),
      cost: (value) => (!value || Number(value) <= 0 ? 'Cost must be greater than 0' : null),
      currency: (value) => (!value ? 'Currency is required' : null),
      periodicity: (value) => (!value ? 'Periodicity is required' : null),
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
      title={initialValues ? 'Edit Subscription' : 'Add New Subscription'}
      centered
    >
      <form onSubmit={form.onSubmit(handleSubmit)}>
        <TextInput
          withAsterisk
          label="Name"
          placeholder="e.g. Netflix"
          {...form.getInputProps('name')}
          mb="sm"
        />
        
        <Group grow mb="sm">
          <NumberInput
            withAsterisk
            label="Cost"
            placeholder="0.00"
            decimalScale={2}
            fixedDecimalScale
            {...form.getInputProps('cost')}
          />
          <Select
            withAsterisk
            label="Currency"
            data={['USD', 'EUR', 'RUB']}
            {...form.getInputProps('currency')}
          />
        </Group>

        <Select
          withAsterisk
          label="Periodicity"
          data={[
            { value: 'WEEK', label: 'Weekly' },
            { value: 'MONTH', label: 'Monthly' },
            { value: 'QUARTER', label: 'Quarterly' },
            { value: 'YEAR', label: 'Yearly' },
            { value: 'CUSTOM', label: 'Custom' },
          ]}
          {...form.getInputProps('periodicity')}
          mb="xl"
        />

        <Group justify="flex-end">
          <Button variant="default" onClick={onClose}>Cancel</Button>
          {/* Notice: disabled={!form.isValid()} ensures Save is disabled until valid */}
          <Button type="submit" disabled={!form.isValid()}>
            Save
          </Button>
        </Group>
      </form>
    </Modal>
  );
}