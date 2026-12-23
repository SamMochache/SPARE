import React from 'react';
import { AlertTriangleIcon } from 'lucide-react';
import { formatKES } from '../../utils/currency';
import { Button } from '../ui/Button';
import { FormField } from '../ui/FormField';
import { inputClass } from '../ui/formStyles';
import type { MpesaState } from './useCheckout';

interface MpesaPanelProps {
  state: MpesaState;
  onChange: (state: MpesaState) => void;
  total: number;
}

export function MpesaPanel({ state, onChange, total }: MpesaPanelProps) {
  const normalized = state.reference.trim().toUpperCase();
  const valid = /^[A-Z0-9]{10}$/.test(normalized);

  return (
    <div className="space-y-3">
      <FormField
        label="M-Pesa transaction code"
        htmlFor="mpesa-reference"
        required
        hint="Enter the 10-character code from the customer's M-Pesa transaction message. Do not ask for or record their M-Pesa PIN."
        error={state.reference.length > 0 && !valid ? 'Enter a valid 10-character alphanumeric transaction code.' : undefined}
      >
        <input
          id="mpesa-reference"
          autoFocus
          autoComplete="off"
          spellCheck={false}
          maxLength={10}
          value={state.reference}
          onChange={(event) => onChange({ reference: event.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 10) })}
          placeholder="e.g. QHX7AB12CD"
          className={`${inputClass} font-mono uppercase tracking-wider`}
        />
      </FormField>
      <div className="rounded-lg border border-warning/30 bg-warning-soft p-3 flex items-start gap-2.5" role="note">
        <AlertTriangleIcon className="w-4 h-4 text-warning mt-0.5 shrink-0" aria-hidden="true" />
        <div className="text-[13px] text-ink">
          <p className="font-medium">Manual record only — not payment verification</p>
          <p className="text-ink-muted mt-1">SPARE records this code against the sale and prevents the same code being used twice. It does not contact Safaricom or confirm that funds reached the business. Reconcile it against the business M-Pesa statement before treating it as received.</p>
          <p className="text-ink-muted mt-1">Sale amount: {formatKES(total)}</p>
        </div>
      </div>
      <Button variant="navy" disabled={!valid} onClick={() => onChange({ reference: normalized })}>
        {valid ? 'Use this transaction code' : 'Enter transaction code'}
      </Button>
    </div>
  );
}
