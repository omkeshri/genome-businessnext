import type { Customer } from "@/services/customer/customer.service";

interface CustomerSelectorProps {
  customers: Customer[];
  selectedCustomer: Customer | null;
  onSelect: (customer: Customer | null) => void;
  onClear: () => void;
}

export default function CustomerSelector({
  customers,
  selectedCustomer,
  onSelect,
  onClear,
}: CustomerSelectorProps) {
  return (
    <div className="border-b border-border bg-muted/30 px-5 py-2.5">
      <div className="flex items-center gap-3 max-w-3xl mx-auto">
        <div className="flex items-center gap-2 shrink-0">
          <svg className="w-4 h-4 text-muted-foreground" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0ZM4.501 20.118a7.5 7.5 0 0 1 14.998 0A17.933 17.933 0 0 1 12 21.75c-2.676 0-5.216-.584-7.499-1.632Z" />
          </svg>
          <label
            htmlFor="customer-select"
            className="text-xs font-medium text-muted-foreground"
          >
            Customer
          </label>
        </div>
        <select
          id="customer-select"
          value={selectedCustomer?.customer_id ?? ""}
          onChange={(e) => {
            const customer = customers.find(
              (c) => c.customer_id === e.target.value,
            );
            onSelect(customer ?? null);
          }}
          className="flex-1 bg-surface border border-input rounded-lg px-3 py-1.5 text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-ring/50 focus:border-primary transition-colors"
        >
          <option value="">Select a customer...</option>
          {customers.map((c) => (
            <option key={c.customer_id} value={c.customer_id}>
              {c.customer_id} — {c.name} ({c.card_product})
            </option>
          ))}
        </select>
        {selectedCustomer && (
          <button
            type="button"
            onClick={onClear}
            className="text-xs text-muted-foreground hover:text-danger transition-colors flex items-center gap-1"
          >
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
            </svg>
            Clear
          </button>
        )}
      </div>
    </div>
  );
}
