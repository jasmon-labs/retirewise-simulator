import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Slider } from '@/components/ui/slider';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { ChevronDown, Play, Settings2 } from 'lucide-react';
import { SimulationConfig, RiskProfile, RISK_PROFILES } from '@/types/simulation';

interface SimulatorFormProps {
  onSubmit: (config: SimulationConfig) => void;
  isLoading: boolean;
}

const formatCurrency = (value: number) => {
  if (value >= 10000000) return `₹${(value / 10000000).toFixed(1)}Cr`;
  if (value >= 100000) return `₹${(value / 100000).toFixed(1)}L`;
  return `₹${value.toLocaleString()}`;
};

const SimulatorForm = ({ onSubmit, isLoading }: SimulatorFormProps) => {
  const [initialCorpus, setInitialCorpus] = useState(5000000);
  const [monthlyContribution, setMonthlyContribution] = useState(50000);
  const [monthlySpending, setMonthlySpending] = useState(80000);
  const [currentAge, setCurrentAge] = useState(30);
  const [retirementAge, setRetirementAge] = useState(55);
  const [riskProfile, setRiskProfile] = useState<RiskProfile>('moderate');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [customMean, setCustomMean] = useState(7);
  const [customVolatility, setCustomVolatility] = useState(12);
  const [simulations, setSimulations] = useState(10000);

  const validationMessage = (() => {
    if (!Number.isInteger(currentAge) || currentAge < 18 || currentAge > 70) {
      return 'Current age must be a whole number between 18 and 70.';
    }
    if (!Number.isInteger(retirementAge) || retirementAge <= currentAge || retirementAge > 80) {
      return 'Retirement age must be a whole number after your current age and no greater than 80.';
    }
    if (showAdvanced && (!Number.isFinite(customMean) || customMean < 1 || customMean > 20)) {
      return 'Expected return must be between 1% and 20%.';
    }
    if (showAdvanced && (!Number.isFinite(customVolatility) || customVolatility < 1 || customVolatility > 30)) {
      return 'Volatility must be between 1% and 30%.';
    }
    if (!Number.isInteger(simulations) || simulations < 1000 || simulations > 100000) {
      return 'Simulation count must be a whole number between 1,000 and 100,000.';
    }
    return null;
  })();

  const handleSubmit = () => {
    if (validationMessage) return;
    const profile = RISK_PROFILES[riskProfile];
    const config: SimulationConfig = {
      initial_corpus: initialCorpus,
      annual_contribution: monthlyContribution * 12,
      annual_spending: monthlySpending * 12,
      current_age: currentAge,
      retirement_age: retirementAge,
      mean_return: showAdvanced ? customMean / 100 : profile.mean,
      volatility: showAdvanced ? customVolatility / 100 : profile.volatility,
      simulations,
      end_age: 95,
    };
    onSubmit(config);
  };

  return (
    <Card className="border-border/50 shadow-lg">
      <CardHeader className="pb-4">
        <CardTitle className="text-lg flex items-center gap-2">
          <Settings2 className="h-5 w-5 text-primary" />
          Accumulation Scenario Inputs
        </CardTitle>
        <CardDescription>Adjust assumptions for the current accumulation-only prototype</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Current Savings */}
        <div className="space-y-3">
          <div className="flex justify-between">
            <Label>Current Savings</Label>
            <span className="text-sm font-semibold text-primary">{formatCurrency(initialCorpus)}</span>
          </div>
          <Slider
            value={[initialCorpus]}
            onValueChange={([v]) => setInitialCorpus(v)}
            min={100000}
            max={50000000}
            step={100000}
            className="cursor-pointer"
          />
        </div>

        {/* Monthly Contribution */}
        <div className="space-y-3">
          <div className="flex justify-between">
            <Label>Monthly Contribution</Label>
            <span className="text-sm font-semibold text-primary">{formatCurrency(monthlyContribution)}</span>
          </div>
          <Slider
            value={[monthlyContribution]}
            onValueChange={([v]) => setMonthlyContribution(v)}
            min={5000}
            max={500000}
            step={5000}
            className="cursor-pointer"
          />
        </div>

        {/* Monthly Spending */}
        <div className="space-y-3">
          <div className="flex justify-between">
            <Label>Monthly Spending (annualized; deducted during accumulation)</Label>
            <span className="text-sm font-semibold text-primary">{formatCurrency(monthlySpending)}</span>
          </div>
          <Slider
            value={[monthlySpending]}
            onValueChange={([v]) => setMonthlySpending(v)}
            min={10000}
            max={500000}
            step={5000}
            className="cursor-pointer"
          />
        </div>

        {/* Age Inputs */}
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            <Label>Current Age</Label>
            <Input
              type="number"
              value={currentAge}
              onChange={(e) => setCurrentAge(Number(e.target.value))}
              min={18}
              max={70}
            />
          </div>
          <div className="space-y-2">
            <Label>Retirement Age</Label>
            <Input
              type="number"
              value={retirementAge}
              onChange={(e) => setRetirementAge(Number(e.target.value))}
              min={currentAge + 1}
              max={80}
            />
          </div>
        </div>

        {/* Risk Profile */}
        <div className="space-y-2">
          <Label>Illustrative Return Profile</Label>
          <Select value={riskProfile} onValueChange={(v: RiskProfile) => setRiskProfile(v)}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="conservative">Lower-return profile (5%, 8% volatility)</SelectItem>
              <SelectItem value="moderate">Middle profile (7%, 12% volatility)</SelectItem>
              <SelectItem value="aggressive">Higher-return profile (10%, 18% volatility)</SelectItem>
            </SelectContent>
          </Select>
        </div>

        {/* Advanced Options */}
        <Collapsible open={showAdvanced} onOpenChange={setShowAdvanced}>
          <CollapsibleTrigger className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors">
            <ChevronDown className={`h-4 w-4 transition-transform ${showAdvanced ? 'rotate-180' : ''}`} />
            Advanced Options
          </CollapsibleTrigger>
          <CollapsibleContent className="space-y-4 pt-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label>Expected Return (%)</Label>
                <Input
                  type="number"
                  value={customMean}
                  onChange={(e) => setCustomMean(Number(e.target.value))}
                  min={1}
                  max={20}
                  step={0.5}
                />
              </div>
              <div className="space-y-2">
                <Label>Volatility (%)</Label>
                <Input
                  type="number"
                  value={customVolatility}
                  onChange={(e) => setCustomVolatility(Number(e.target.value))}
                  min={1}
                  max={30}
                  step={0.5}
                />
              </div>
            </div>
            <div className="space-y-2">
              <Label>Simulations</Label>
              <Input
                type="number"
                value={simulations}
                onChange={(e) => setSimulations(Number(e.target.value))}
                min={1000}
                max={100000}
                step={1000}
              />
            </div>
          </CollapsibleContent>
        </Collapsible>

        {/* Submit Button */}
        {validationMessage && (
          <p className="text-sm text-destructive" role="alert">{validationMessage}</p>
        )}
        <Button onClick={handleSubmit} disabled={isLoading || Boolean(validationMessage)} className="w-full" size="lg">
          {isLoading ? (
            <span className="flex items-center gap-2">
              <span className="animate-spin">⏳</span> Running Simulation...
            </span>
          ) : (
            <span className="flex items-center gap-2">
              <Play className="h-4 w-4" /> Run Simulation
            </span>
          )}
        </Button>
      </CardContent>
    </Card>
  );
};

export default SimulatorForm;
