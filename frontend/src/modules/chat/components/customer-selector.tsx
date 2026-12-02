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
    <div className="border-b border-border bg-surface px-4 py-3">
      <div className="flex items-center gap-3 max-w-3xl mx-auto">
        <label
          htmlFor="customer-select"
          className="text-xs font-medium text-muted-foreground shrink-0"
        >
          Customer
        </label>
        <select
          id="customer-select"
          value={selectedCustomer?.customer_id ?? ""}
          onChange={(e) => {
            const customer = customers.find(
              (c) => c.customer_id === e.target.value,
            );
            onSelect(customer ?? null);
          }}
          className="flex-1 bg-background border border-input rounded-lg px-3 py-2 text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-ring/50 focus:border-primary transition-colors"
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
            className="text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            Clear chat
          </button>
        )}
      </div>
    </div>
  );
}
