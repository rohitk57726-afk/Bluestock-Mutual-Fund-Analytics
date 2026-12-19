
-- QUERY 1: Mutual fund category analysis
SELECT
    category,
    COUNT(*) AS total_funds
FROM fund_master
GROUP BY category
ORDER BY total_funds DESC;

-- QUERY 2: Top 10 funds by 3-year returns
SELECT
    scheme_name,
    fund_house,
    category,
    return_3yr_pct,
    sharpe_ratio,
    max_drawdown_pct
FROM fund_performance
ORDER BY return_3yr_pct DESC
LIMIT 10;

-- QUERY 3: Latest AUM by fund house
SELECT
    fund_house,
    date,
    aum_crore,
    num_schemes
FROM aum_history
WHERE date = (
    SELECT MAX(date) FROM aum_history
)
ORDER BY aum_crore DESC;

-- QUERY 4: Category-wise net inflows
SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow
FROM category_net_inflow
GROUP BY category
ORDER BY total_net_inflow DESC;

-- QUERY 5: Latest 12 months of SIP trends
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM sip_monthly_trends
ORDER BY month DESC
LIMIT 12;

-- QUERY 6: Investor transaction behaviour
SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- QUERY 7: Sector-wise portfolio concentration
SELECT
    sector,
    COUNT(DISTINCT amfi_code) AS number_of_funds,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM fund_holdings
GROUP BY sector
ORDER BY total_market_value_cr DESC;

-- QUERY 8: City-tier investor analysis
SELECT
    city_tier,
    COUNT(DISTINCT investor_id) AS unique_investors,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount
FROM investor_transactions
GROUP BY city_tier
ORDER BY total_transaction_amount DESC;
