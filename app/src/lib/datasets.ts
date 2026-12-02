import type { DatasetCopy } from './types';

export const DATASET_COPY: Record<string, DatasetCopy> = {
  saas_growth: {
    tagline: 'B2B SaaS · self-serve and sales-assisted',
    description:
      'A subscription business with a clean billing story and a messier engagement story. The gap between the two is where the analysis lives.',
    tables: {
      accounts: {
        description:
          'The customer account, its plan, size, acquisition source, and lifecycle.',
        grain: 'One row per account',
        columns: {
          account_id: 'Primary key. Use this for distinct account counts.',
          status: 'Current lifecycle state at extract time: active, trial, or churned.',
          seats: 'Purchased seats. A zero is a data-quality signal, not a tiny account.',
          is_internal: 'Internal sandbox accounts. Exclude them from customer analysis.',
          trial_started_at: 'When the trial began. Empty if the account never trialed.',
          converted_at: 'When the account converted to paid. Empty for trials.',
          churned_at: 'When the account churned. Empty for active accounts.',
        },
      },
      subscriptions: {
        description:
          'Subscription periods, including upgrades and cancellations. One account can have more than one period.',
        grain: 'One row per subscription period',
        columns: {
          subscription_id: 'Primary key for the period.',
          account_id: 'Foreign key to accounts.',
          started_at: 'First day the period was live.',
          ended_at: 'Last day the period was live. Empty means still open.',
          status: 'Current status of that period: active or canceled.',
          mrr: 'Monthly recurring revenue for the period.',
        },
      },
      events: {
        description: 'Product usage events. Activity is not the same as billing.',
        grain: 'One row per product event',
        columns: {
          account_id: 'Foreign key to accounts.',
          event_name: 'The action: login, dashboard_view, report_export, and so on.',
          occurred_at: 'Timestamp of the event.',
        },
      },
      support_tickets: {
        description: 'Support contacts, resolution timestamps, priority, and satisfaction.',
        grain: 'One row per ticket',
        columns: {
          opened_at: 'When the ticket was opened.',
          resolved_at: 'When it was resolved. Empty means still open.',
          satisfaction: 'Post-resolution score from 1 to 5. Empty when unresolved or not surveyed.',
        },
      },
    },
  },
  ecommerce: {
    tagline: 'Direct-to-consumer · six categories',
    description:
      'Orders, line items, products, customers, and returns. A rich place to practice revenue, basket, rate, and concentration analysis.',
    tables: {
      customers: {
        description: 'Customer signup and acquisition attributes.',
        grain: 'One row per customer',
        columns: {
          customer_id: 'Primary key.',
          acquisition_channel: 'Where the customer first came from. Self-reported or last-touch.',
        },
      },
      orders: {
        description: 'Order headers with status, channel, and date.',
        grain: 'One row per order',
        columns: {
          status: 'completed, cancelled, returned, or pending. Revenue problems usually use completed only.',
          channel: 'web, mobile, marketplace, or store.',
        },
      },
      order_items: {
        description: 'The line items inside each order, with quantity, price, and discount.',
        grain: 'One row per order line',
        columns: {
          quantity: 'Units purchased on the line.',
          unit_price: 'Price per unit before discount.',
          discount: 'Discount rate from 0 to 0.40. Revenue = quantity × unit_price × (1 − discount).',
        },
      },
      products: {
        description: 'Product dimension with category, cost, and list price.',
        grain: 'One row per product',
      },
      returns: {
        description: 'Returned line items, with a reason and return date.',
        grain: 'One row per returned line item',
        columns: {
          order_item_id: 'Foreign key to order_items. One returned line item appears once.',
        },
      },
    },
  },
  payments_risk: {
    tagline: 'Payments platform · consumer, SMB, enterprise',
    description:
      'Transactions, merchants, customers, and chargebacks. Practice joins, anti-joins, rates, and the difference between volume and risk.',
    tables: {
      customers: {
        description: 'Customer segment, country, and risk tier.',
        grain: 'One row per customer',
      },
      merchants: {
        description: 'Merchant dimension with category and country.',
        grain: 'One row per merchant',
        columns: {
          merchant_id: 'Primary key. The category lives here, not on the transaction.',
        },
      },
      transactions: {
        description: 'Payment attempts with amount, status, method, and timestamp.',
        grain: 'One row per transaction',
        columns: {
          status: 'captured, failed, refunded, or pending. Chargeback rates usually use captured.',
          amount: 'Transaction amount in the local currency field.',
        },
      },
      chargebacks: {
        description: 'Chargebacks opened against captured transactions.',
        grain: 'One row per chargeback',
        columns: {
          transaction_id: 'Foreign key to transactions. A transaction can have at most one chargeback here.',
          opened_at: 'When the chargeback was opened, not when the transaction occurred.',
        },
      },
    },
  },
  city_services: {
    tagline: '311 service requests · 12 neighborhoods',
    description:
      'A fictional city’s request system with agencies, service targets, neighborhoods, and a backlog. Practice time, SLA, normalization, and aging.',
    tables: {
      neighborhoods: {
        description: 'Population and district for each neighborhood.',
        grain: 'One row per neighborhood',
        columns: {
          population: 'Resident population. Use it to normalize demand.',
        },
      },
      sla_targets: {
        description: 'Target resolution hours by agency and service type.',
        grain: 'One row per agency + service type',
        columns: {
          target_hours: 'The service-level target used to define a breach.',
        },
      },
      requests: {
        description: '311 requests with creation, closure, agency, service, and status.',
        grain: 'One row per request',
        columns: {
          status: 'closed, open, or in_progress. Open work has no resolution time yet.',
          closed_at: 'When the request closed. Empty for open work.',
          service_type: 'Used with agency to join the SLA target.',
        },
      },
      budgets: {
        description: 'Agency budget by fiscal year.',
        grain: 'One row per agency + fiscal year',
      },
    },
  },
  campaign_performance: {
    tagline: 'Growth marketing · six channels',
    description:
      'Campaigns, daily spend, and conversion outcomes. Practice ratios, ranking, pacing, and the difference between spend and return.',
    tables: {
      campaigns: {
        description: 'Campaign metadata with channel, budget, objective, and flight dates.',
        grain: 'One row per campaign',
        columns: {
          channel: 'The acquisition channel used in ROAS and CAC analysis.',
          budget: 'Planned budget, not necessarily spent budget.',
        },
      },
      daily_spend: {
        description: 'Daily spend, impressions, and clicks by campaign.',
        grain: 'One row per campaign + day',
        columns: {
          clicks: 'Used as the denominator for conversion rate.',
        },
      },
      conversions: {
        description: 'Daily conversions, revenue, and new customers by campaign.',
        grain: 'One row per campaign + day with conversions',
        columns: {
          new_customers: 'The denominator for CAC. Not the same as conversions.',
          revenue: 'Attributed revenue for the day.',
        },
      },
    },
  },
  care_operations: {
    tagline: 'Hospital network · six departments',
    description:
      'Synthetic encounters, departments, patients, and staffing. Practice waits, readmissions, LWBS, length of stay, and scorecards without real patient data.',
    tables: {
      patients: {
        description: 'De-identified patient attributes: age band, sex, region, insurance.',
        grain: 'One row per patient',
      },
      departments: {
        description: 'Department dimension with floor and bed count.',
        grain: 'One row per department',
      },
      encounters: {
        description: 'Encounter flow from arrival through triage, being seen, and discharge.',
        grain: 'One row per encounter',
        columns: {
          arrived_at: 'When the patient arrived.',
          triaged_at: 'When triage was completed.',
          seen_at: 'When the patient was seen. Empty for LWBS.',
          discharged_at: 'When the encounter ended. Empty for LWBS.',
          status: 'discharged, admitted, transferred, or left_without_being_seen.',
          readmitted_30d: 'Readmission flag for discharged patients.',
        },
      },
      staffing: {
        description: 'Daily nurse and physician staffing by department.',
        grain: 'One row per department + shift date',
      },
    },
  },
};

export const DIFFICULTY_COPY = {
  foundation: 'Foundation',
  working: 'Working',
  stretch: 'Stretch',
} as const;
