import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { CheckCircle, XCircle, Clock, AlertCircle, Activity, FileText, GitBranch } from 'lucide-react';

const API_URL = `http://${window.location.hostname}:9000/api`;

interface DashboardStats {
  total_tests: number;
  total_runs: number;
  pass_rate: number;
  avg_duration_ms: number;
  flaky_tests: number;
  healing_events: number;
  coverage_percentage: number;
}

interface Test {
  id: number;
  title: string;
  description: string;
  type: string;
  priority: string;
  jira_key?: string;
  created_at: string;
}

interface TestRun {
  id: number;
  started_at: string;
  completed_at?: string;
  status: string;
  summary: any;
}

interface TraceabilityItem {
  requirement_key: string;
  requirement_summary: string;
  test_id: number;
  test_title: string;
  test_type: string;
  status?: string;
  last_run_date?: string;
}

function App() {
  const [projectId, setProjectId] = useState<number>(1);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [tests, setTests] = useState<Test[]>([]);
  const [runs, setRuns] = useState<TestRun[]>([]);
  const [traceability, setTraceability] = useState<TraceabilityItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 30000);
    return () => clearInterval(interval);
  }, [projectId]);

  const loadDashboardData = async () => {
    try {
      const [statsRes, testsRes, runsRes] = await Promise.all([
        fetch(`${API_URL}/dashboard/stats?project_id=${projectId}`),
        fetch(`${API_URL}/projects/${projectId}/tests`),
        fetch(`${API_URL}/projects/${projectId}/runs`)
      ]);

      if (statsRes.ok) setStats(await statsRes.json());
      if (testsRes.ok) setTests(await testsRes.json());
      if (runsRes.ok) setRuns(await runsRes.json());
      
      setLoading(false);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      setLoading(false);
    }
  };

  const loadTraceability = async () => {
    try {
      const response = await fetch(`${API_URL}/traceability-matrix`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ project_id: projectId })
      });
      if (response.ok) {
        const data = await response.json();
        setTraceability(data.items);
      }
    } catch (error) {
      console.error('Error loading traceability matrix:', error);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'passed': return 'text-green-600';
      case 'failed': return 'text-red-600';
      case 'running': return 'text-blue-600';
      case 'pending': return 'text-yellow-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed': return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'failed': return <XCircle className="w-5 h-5 text-red-600" />;
      case 'running': return <Clock className="w-5 h-5 text-blue-600" />;
      case 'pending': return <AlertCircle className="w-5 h-5 text-yellow-600" />;
      default: return <Activity className="w-5 h-5 text-gray-600" />;
    }
  };

  const testTypeData = tests.reduce((acc, test) => {
    const type = test.type;
    acc[type] = (acc[type] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const pieData = Object.entries(testTypeData).map(([name, value]) => ({ name, value }));
  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-xl">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Agentic Testing Platform</h1>
          <p className="text-gray-600">Enterprise Test Automation Dashboard</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">Total Tests</CardTitle>
              <FileText className="w-4 h-4 text-gray-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.total_tests || 0}</div>
              <p className="text-xs text-gray-500 mt-1">Across all types</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">Test Runs</CardTitle>
              <Activity className="w-4 h-4 text-gray-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.total_runs || 0}</div>
              <p className="text-xs text-gray-500 mt-1">Total executions</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">Pass Rate</CardTitle>
              <CheckCircle className="w-4 h-4 text-green-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.pass_rate.toFixed(1) || 0}%</div>
              <p className="text-xs text-gray-500 mt-1">Success rate</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">Coverage</CardTitle>
              <GitBranch className="w-4 h-4 text-blue-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.coverage_percentage.toFixed(1) || 0}%</div>
              <p className="text-xs text-gray-500 mt-1">Requirements covered</p>
            </CardContent>
          </Card>
        </div>

        <Tabs defaultValue="tests" className="space-y-6">
          <TabsList>
            <TabsTrigger value="tests">Tests</TabsTrigger>
            <TabsTrigger value="runs">Test Runs</TabsTrigger>
            <TabsTrigger value="analytics">Analytics</TabsTrigger>
            <TabsTrigger value="traceability" onClick={loadTraceability}>Traceability</TabsTrigger>
          </TabsList>

          <TabsContent value="tests" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Test Cases</CardTitle>
                <CardDescription>All generated and automated test cases</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {tests.map((test) => (
                    <div key={test.id} className="border rounded-lg p-4 hover:bg-gray-50 transition">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <h3 className="font-semibold text-lg">{test.title}</h3>
                          <p className="text-gray-600 text-sm mt-1">{test.description}</p>
                          <div className="flex gap-2 mt-3">
                            <Badge variant="outline">{test.type}</Badge>
                            <Badge variant="secondary">{test.priority}</Badge>
                            {test.jira_key && (
                              <Badge className="bg-blue-100 text-blue-800">{test.jira_key}</Badge>
                            )}
                          </div>
                        </div>
                        <div className="text-xs text-gray-500">
                          {new Date(test.created_at).toLocaleDateString()}
                        </div>
                      </div>
                    </div>
                  ))}
                  {tests.length === 0 && (
                    <div className="text-center py-8 text-gray-500">
                      No tests generated yet. Use the Angular UI to generate tests.
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="runs" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Test Execution History</CardTitle>
                <CardDescription>Recent test run results</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {runs.map((run) => (
                    <div key={run.id} className="border rounded-lg p-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          {getStatusIcon(run.status)}
                          <div>
                            <div className="font-semibold">Run #{run.id}</div>
                            <div className="text-sm text-gray-500">
                              Started: {new Date(run.started_at).toLocaleString()}
                            </div>
                          </div>
                        </div>
                        <Badge className={getStatusColor(run.status)}>{run.status}</Badge>
                      </div>
                    </div>
                  ))}
                  {runs.length === 0 && (
                    <div className="text-center py-8 text-gray-500">
                      No test runs yet.
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="analytics" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>Test Distribution by Type</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={pieData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {pieData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Self-Healing Statistics</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Healing Events</span>
                      <span className="text-2xl font-bold">{stats?.healing_events || 0}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Flaky Tests</span>
                      <span className="text-2xl font-bold">{stats?.flaky_tests || 0}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Avg Duration</span>
                      <span className="text-2xl font-bold">
                        {((stats?.avg_duration_ms || 0) / 1000).toFixed(1)}s
                      </span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="traceability" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Requirements Traceability Matrix</CardTitle>
                <CardDescription>Mapping between requirements and test cases</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b">
                        <th className="text-left p-2">Requirement</th>
                        <th className="text-left p-2">Test Case</th>
                        <th className="text-left p-2">Type</th>
                        <th className="text-left p-2">Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {traceability.map((item, index) => (
                        <tr key={index} className="border-b hover:bg-gray-50">
                          <td className="p-2">
                            <div className="font-semibold">{item.requirement_key}</div>
                            <div className="text-sm text-gray-500">{item.requirement_summary}</div>
                          </td>
                          <td className="p-2">{item.test_title}</td>
                          <td className="p-2">
                            <Badge variant="outline">{item.test_type}</Badge>
                          </td>
                          <td className="p-2">
                            {item.status && (
                              <Badge className={getStatusColor(item.status)}>{item.status}</Badge>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {traceability.length === 0 && (
                    <div className="text-center py-8 text-gray-500">
                      No traceability data available yet.
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

export default App
