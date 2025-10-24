import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  LinearProgress,
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';

interface ExtractedTable {
  page?: number;
  columns?: string[];
  rows?: string[][];
  table_index?: number;
  extraction_engine?: string;
}

interface FinanceSummary {
  boq_found?: boolean;
  unit_rate_coverage?: number;
  budget_total?: number;
  boq_tables?: Array<{ index?: number; page?: number }>;
}

interface FinanceAnalysisCardProps {
  tables: ExtractedTable[];
  auditFinanceSummary?: FinanceSummary;
}

const normalizeCols = (cols?: string[]): string[] =>
  (cols || []).map((c) => (c || '').toString().trim());

const isBOQHeader = (cols: string[]): boolean => {
  const joined = cols.join('|').toLowerCase();
  const hasItem = ['item', 'description', 'particulars', 'work description'].some((k) => joined.includes(k));
  const hasQty = ['qty', 'quantity'].some((k) => joined.includes(k));
  const hasRate = ['rate', 'unit rate', 'per unit'].some((k) => joined.includes(k));
  const hasAmt = ['amount', 'amt', 'total'].some((k) => joined.includes(k));
  return hasItem && hasQty && hasRate && hasAmt;
};

const firstIndex = (cols: string[], keys: string[]): number => {
  const lcols = cols.map((c) => c.toLowerCase());
  for (let i = 0; i < lcols.length; i++) {
    for (const k of keys) {
      if (lcols[i].includes(k)) return i;
    }
  }
  return -1;
};

const asFloat = (v: any): number | null => {
  if (v === null || v === undefined) return null;
  const s = String(v).replace(/[,₹]/g, '').replace(/INR/i, '').trim();
  const m = s.match(/-?\d+(?:\.\d+)?/);
  if (!m) return null;
  const n = parseFloat(m[0]);
  return isNaN(n) ? null : n;
};

const FinanceAnalysisCard: React.FC<FinanceAnalysisCardProps> = ({ tables, auditFinanceSummary }) => {
  const [boqTables, setBoqTables] = React.useState<ExtractedTable[]>([]);
  const [summary, setSummary] = React.useState({ total: 0, items: 0, tables: 0, unitRateCoverage: 0 });

  React.useEffect(() => {
    const list = (tables || []).filter((t) => isBOQHeader(normalizeCols(t.columns)));

    // Compute unit-rate coverage and total
    let hits = 0;
    let denom = 0;
    let total = 0;
    for (const t of list) {
      const cols = normalizeCols(t.columns);
      const qtyIdx = firstIndex(cols, ['qty', 'quantity']);
      const rateIdx = firstIndex(cols, ['rate', 'unit rate', 'per unit']);
      const amtIdx = firstIndex(cols, ['amount', 'amt', 'total']);
      for (const r of t.rows || []) {
        if (!Array.isArray(r) || r.length === 0) continue;
        const q = qtyIdx >= 0 && qtyIdx < r.length ? asFloat(r[qtyIdx]) : null;
        const rt = rateIdx >= 0 && rateIdx < r.length ? asFloat(r[rateIdx]) : null;
        const amt = amtIdx >= 0 && amtIdx < r.length ? asFloat(r[amtIdx]) : null;
        if (q !== null || rt !== null) {
          denom += 1;
          if (q !== null && rt !== null) hits += 1;
        }
        if (amt !== null) total += amt;
      }
    }
    setBoqTables(list);
    setSummary({
      total,
      items: list.reduce((acc, t) => acc + (t.rows?.length || 0), 0),
      tables: list.length,
      unitRateCoverage: denom > 0 ? hits / denom : 0,
    });
  }, [tables]);

  // Build top items by amount (approx) from first amount column
  const topItems: Array<{ label: string; amount: number }> = React.useMemo(() => {
    const out: Array<{ label: string; amount: number }> = [];
    for (const t of boqTables) {
      const cols = normalizeCols(t.columns);
      const descIdx = firstIndex(cols, ['description', 'particulars', 'item']);
      const amtIdx = firstIndex(cols, ['amount', 'amt', 'total']);
      for (const r of t.rows || []) {
        if (!Array.isArray(r) || r.length === 0) continue;
        const label = descIdx >= 0 && descIdx < r.length ? (r[descIdx] || '').toString().slice(0, 64) : 'Item';
        const amt = amtIdx >= 0 && amtIdx < r.length ? asFloat(r[amtIdx]) : null;
        if (amt !== null && amt > 0) out.push({ label, amount: amt });
      }
    }
    out.sort((a, b) => b.amount - a.amount);
    return out.slice(0, 10);
  }, [boqTables]);

  return (
    <Card elevation={3}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6" fontWeight="bold">BOQ / Budget Overview</Typography>
          <Box display="flex" gap={1} flexWrap="wrap">
            <Chip label={`BOQ Tables: ${summary.tables}`} size="small" variant="outlined" />
            <Chip label={`Items: ${summary.items}`} size="small" variant="outlined" />
            <Chip label={`Unit-rate Coverage: ${Math.round(summary.unitRateCoverage * 100)}%`} size="small" variant="outlined" />
            <Chip label={`Budget Total: ${Math.round(summary.total)}`} size="small" variant="outlined" />
          </Box>
        </Box>

        {/* Budget breakdown (Top items) */}
        <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
          Top Items by Amount
        </Typography>
        {topItems.length === 0 ? (
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            No BOQ-like tables detected.
          </Typography>
        ) : (
          <Box sx={{ mb: 2 }}>
            {topItems.map((it, idx) => {
              const pct = summary.total > 0 ? Math.min(100, Math.max(0, (it.amount / summary.total) * 100)) : 0;
              return (
                <Box key={idx} sx={{ mb: 1 }}>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={0.5}>
                    <Typography variant="body2" sx={{ mr: 1, maxWidth: '70%' }} noWrap title={it.label}>
                      {it.label}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">{Math.round(it.amount)}</Typography>
                  </Box>
                  <LinearProgress variant="determinate" value={pct} sx={{ height: 8, borderRadius: 4 }} />
                </Box>
              );
            })}
          </Box>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Tables view */}
        {boqTables.map((t, i) => {
          const cols = normalizeCols(t.columns);
          return (
            <Accordion key={`boq-${i}`}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}> 
                <Box display="flex" alignItems="center" gap={2}>
                  <Typography variant="subtitle2">BOQ Table {i + 1}</Typography>
                  {typeof t.page === 'number' && <Chip label={`Page ${t.page}`} size="small" />}
                  {t.extraction_engine && <Chip label={t.extraction_engine} size="small" variant="outlined" />}
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Box sx={{ overflowX: 'auto' }}>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        {cols.map((c, ci) => (
                          <TableCell key={ci} sx={{ whiteSpace: 'nowrap' }}>{c || `Col ${ci + 1}`}</TableCell>
                        ))}
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {(t.rows || []).slice(0, 20).map((row, ri) => (
                        <TableRow key={ri}>
                          {cols.map((_, ci) => (
                            <TableCell key={ci} sx={{ whiteSpace: 'nowrap' }}>{row?.[ci] ?? ''}</TableCell>
                          ))}
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </Box>
                {(t.rows || []).length > 20 && (
                  <Typography variant="caption" color="text.secondary">
                    Showing first 20 rows
                  </Typography>
                )}
              </AccordionDetails>
            </Accordion>
          );
        })}
      </CardContent>
    </Card>
  );
};

export default FinanceAnalysisCard;
