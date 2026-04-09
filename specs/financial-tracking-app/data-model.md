# Data Model: Financial Tracking App

## Entities

### Transaction
Represents a financial transaction (either income or expense)

**Fields**:
- `id`: Integer (Primary Key, Auto-generated)
- `amount`: Decimal (Positive number, required)
- `type`: String (Enum: "income" or "expense", required)
- `category`: String (Text, required, max 50 characters)
- `date`: Date (Required, defaults to current date)
- `created_at`: DateTime (Timestamp, auto-generated)
- `updated_at`: DateTime (Timestamp, auto-generated)

**Validation Rules**:
- Amount must be a positive number
- Type must be either "income" or "expense"
- Category must not be empty and must be 50 characters or less
- Date must be a valid date (past, present, or future)

**State Transitions**:
- Created: When transaction is first added
- Updated: When transaction details are modified
- Deleted: When transaction is removed (soft delete implemented)

### Category
Represents transaction categories for organizing finances

**Fields**:
- `id`: Integer (Primary Key, Auto-generated)
- `name`: String (Unique, required, max 50 characters)
- `created_at`: DateTime (Timestamp, auto-generated)
- `is_default`: Boolean (Whether this is a default category)

**Validation Rules**:
- Name must be unique
- Name must not be empty and must be 50 characters or less
- Default categories cannot be deleted

### Balance
Calculated representation of financial position

**Fields**:
- `total_income`: Decimal (Sum of all income transactions)
- `total_expenses`: Decimal (Sum of all expense transactions)
- `net_balance`: Decimal (Total income minus total expenses)
- `as_of_date`: Date (Date of calculation)

## Relationships

### Transaction to Category
- Each transaction belongs to one category
- Foreign key: `transaction.category_id` references `category.id`
- Categories can have multiple transactions

## Database Schema

```sql
-- Enable UUID extension if not already enabled
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Categories table
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) NOT NULL UNIQUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_default BOOLEAN DEFAULT FALSE
);

-- Transactions table
CREATE TABLE transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    type VARCHAR(10) NOT NULL CHECK (type IN ('income', 'expense')),
    category_id UUID NOT NULL,
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX idx_transactions_date ON transactions(date);
CREATE INDEX idx_transactions_type ON transactions(type);
CREATE INDEX idx_transactions_category_id ON transactions(category_id);
CREATE INDEX idx_transactions_created_at ON transactions(created_at);

-- Row Level Security (RLS) setup for multi-tenancy if needed in future
-- ALTER TABLE transactions ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE categories ENABLE ROW LEVEL SECURITY;

-- Supabase Realtime setup
-- Enable Realtime for live updates if needed in future
-- ALTER PUBLICATION supabase_realtime ADD TABLE transactions;
-- ALTER PUBLICATION supabase_realtime ADD TABLE categories;
```

## Validation Rules

### Transaction Validation
1. Amount validation: Positive numeric value with up to 2 decimal places
2. Type validation: Must be either "income" or "expense"
3. Category validation: Must exist in categories table
4. Date validation: Must be a valid date

### Category Validation
1. Uniqueness: Category names must be unique
2. Length: Category names must be 50 characters or less
3. Non-empty: Category names cannot be empty

## Indexes
- Index on `transactions.date` for efficient date-based queries
- Index on `transactions.type` for efficient type-based queries
- Index on `transactions.category_id` for efficient category-based queries