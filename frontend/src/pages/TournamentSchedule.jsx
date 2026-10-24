
import { useCallback, useEffect, useMemo, useState } from "react";
import axios from "axios";
import ForceGraph2D from "react-force-graph-2d";

const API_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const SLOT_COLORS = [
  "#38bdf8",
  "#f472b6",
  "#34d399",
  "#fbbf24",
  "#a78bfa",
  "#fb923c",
  "#2dd4bf",
  "#f87171",
];

function slotColor(slot) {
  if (!slot) return "#94a3b8";
  return SLOT_COLORS[(slot - 1) % SLOT_COLORS.length];
}

export default function TournamentSchedule({
  tournamentId,
  token,
  isAdmin = false,
}) {
  const [graphData, setGraphData] = useState({
    nodes: [],
    links: [],
    statistics: null,
  });

  const [events, setEvents] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [view, setView] = useState("graph");

  const headers = useMemo(
    () => ({
      Authorization: `Bearer ${token}`,
    }),
    [token]
  );

  const loadData = useCallback(async () => {
    if (!tournamentId || !token) {
      setError("A tournament ID and login token are required.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [graphResponse, scheduleResponse] = await Promise.all([
        axios.get(
          `${API_URL}/api/tournaments/${tournamentId}/conflict-graph`,
          { headers }
        ),
        axios.get(
          `${API_URL}/api/tournaments/${tournamentId}/schedule`,
          { headers }
        ),
      ]);

      const graph = graphResponse.data.graph;
      const scheduledEvents = scheduleResponse.data.events || [];

      const slotsById = new Map(
        scheduledEvents.map((event) => [
          event.id,
          event.schedule_slot,
        ])
      );

      setGraphData({
        nodes: graph.nodes.map((node) => ({
          ...node,
          schedule_slot: slotsById.get(node.id) ?? null,
        })),
        links: graph.edges.map((edge) => ({
          ...edge,
          source: edge.source,
          target: edge.target,
        })),
        statistics: graph.statistics,
      });

      setEvents(scheduledEvents);
      setStatistics(graph.statistics);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Could not load the graph and schedule. Check your API and login."
      );
    } finally {
      setLoading(false);
    }
  }, [tournamentId, token, headers]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  async function generateSchedule() {
    if (!isAdmin) {
      setError("Only an admin can generate a schedule.");
      return;
    }

    setGenerating(true);
    setError("");
    setMessage("");

    try {
      const response = await axios.post(
        `${API_URL}/api/tournaments/${tournamentId}/generate-schedule`,
        {},
        { headers }
      );

      const result = response.data;

      if (!result.validation?.valid) {
        setError(
          "The generated schedule failed conflict validation. Please review the backend response."
        );
      } else {
        setMessage(
          `Schedule generated successfully using ${result.statistics.total_time_slots} time slot(s).`
        );
      }

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Schedule generation failed."
      );
    } finally {
      setGenerating(false);
    }
  }

  const handleNodeClick = useCallback((node) => {
    setSelectedEvent(node);
  }, []);

  const groupedEvents = useMemo(() => {
    const groups = {};

    for (const event of events) {
      const slot = event.schedule_slot ?? "Unassigned";

      if (!groups[slot]) {
        groups[slot] = [];
      }

      groups[slot].push(event);
    }

    return Object.entries(groups).sort(([a], [b]) => {
      if (a === "Unassigned") return 1;
      if (b === "Unassigned") return -1;
      return Number(a) - Number(b);
    });
  }, [events]);

  if (!tournamentId || !token) {
    return (
      <main className="min-h-screen bg-slate-950 p-6 text-slate-100">
        <p>Please provide a tournament ID and valid login token.</p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-950 p-4 text-slate-100 sm:p-8">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-medium text-cyan-400">
              KARATGRAPH / TOURNAMENT ANALYTICS
            </p>
            <h1 className="mt-2 text-3xl font-bold">
              Conflict Graph & Schedule
            </h1>
            <p className="mt-2 text-sm text-slate-400">
              Explore event conflicts and generated time-slot assignments.
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              onClick={loadData}
              disabled={loading || generating}
              className="rounded-lg border border-slate-700 px-4 py-2 hover:bg-slate-800 disabled:opacity-50"
            >
              Refresh
            </button>

            {isAdmin && (
              <button
                onClick={generateSchedule}
                disabled={generating || loading}
                className="rounded-lg bg-cyan-500 px-4 py-2 font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
              >
                {generating ? "Generating..." : "Generate Schedule"}
              </button>
            )}
          </div>
        </header>

        {error && (
          <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-300">
            {error}
          </div>
        )}

        {message && (
          <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-4 text-emerald-300">
            {message}
          </div>
        )}

        {loading ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-10 text-center text-slate-400">
            Loading tournament data...
          </div>
        ) : (
          <>
            <section className="grid grid-cols-2 gap-3 lg:grid-cols-4">
              <StatCard
                label="Total Events"
                value={statistics?.total_events ?? 0}
              />
              <StatCard
                label="Conflicts"
                value={statistics?.total_conflicts ?? 0}
              />
              <StatCard
                label="Graph Density"
                value={statistics?.density ?? 0}
              />
              <StatCard
                label="Scheduled Events"
                value={events.length}
              />
            </section>

            <section className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
              <div className="flex flex-wrap gap-2 border-b border-slate-800 p-4">
                <button
                  onClick={() => setView("graph")}
                  className={`rounded-lg px-4 py-2 text-sm ${
                    view === "graph"
                      ? "bg-cyan-500 font-semibold text-slate-950"
                      : "bg-slate-800 text-slate-300"
                  }`}
                >
                  Conflict Graph
                </button>

                <button
                  onClick={() => setView("schedule")}
                  className={`rounded-lg px-4 py-2 text-sm ${
                    view === "schedule"
                      ? "bg-cyan-500 font-semibold text-slate-950"
                      : "bg-slate-800 text-slate-300"
                  }`}
                >
                  Coloured Schedule
                </button>
              </div>

              {view === "graph" ? (
                <div>
                  <div className="border-b border-slate-800 px-4 py-3 text-sm text-slate-400">
                    Select a node to view event details. Connected nodes
                    represent events sharing a competitor.
                  </div>

                  {graphData.nodes.length === 0 ? (
                    <p className="p-10 text-center text-slate-400">
                      No events found. Add tournament matches first.
                    </p>
                  ) : (
                    <div className="h-[520px] w-full">
                      <ForceGraph2D
                        graphData={{
                          nodes: graphData.nodes,
                          links: graphData.links,
                        }}
                        nodeId="id"
                        nodeLabel={(node) =>
                          `${node.discipline} · ${node.gender} · ${node.category}`
                        }
                        nodeColor={(node) =>
                          slotColor(node.schedule_slot)
                        }
                        nodeRelSize={7}
                        linkColor={() => "#64748b"}
                        linkWidth={1.5}
                        linkDirectionalParticles={1}
                        linkDirectionalParticleWidth={2}
                        onNodeClick={handleNodeClick}
                        cooldownTicks={100}
                        enableNodeDrag
                      />
                    </div>
                  )}

                  <div className="flex flex-wrap gap-4 border-t border-slate-800 p-4 text-xs text-slate-300">
                    {SLOT_COLORS.slice(
                      0,
                      Math.min(
                        5,
                        Math.max(
                          1,
                          ...graphData.nodes.map(
                            (node) => node.schedule_slot || 0
                          )
                        )
                      )
                    ).map((color, index) => (
                      <div key={color} className="flex items-center gap-2">
                        <span
                          className="h-3 w-3 rounded-full"
                          style={{ backgroundColor: color }}
                        />
                        Slot {index + 1}
                      </div>
                    ))}
                    <div className="flex items-center gap-2">
                      <span className="h-3 w-3 rounded-full bg-slate-400" />
                      Unassigned
                    </div>
                  </div>

                  {selectedEvent && (
                    <div className="border-t border-slate-800 p-5">
                      <div className="flex items-start justify-between gap-4">
                        <h2 className="font-semibold">
                          Event #{selectedEvent.match_number}
                        </h2>
                        <button
                          onClick={() => setSelectedEvent(null)}
                          className="text-sm text-slate-400 hover:text-white"
                        >
                          Close
                        </button>
                      </div>

                      <div className="mt-3 grid gap-2 text-sm sm:grid-cols-2">
                        <p>
                          <span className="text-slate-400">Discipline:</span>{" "}
                          {selectedEvent.discipline}
                        </p>
                        <p>
                          <span className="text-slate-400">Gender:</span>{" "}
                          {selectedEvent.gender}
                        </p>
                        <p>
                          <span className="text-slate-400">Format:</span>{" "}
                          {selectedEvent.event_format}
                        </p>
                        <p>
                          <span className="text-slate-400">Category:</span>{" "}
                          {selectedEvent.category}
                        </p>
                        <p>
                          <span className="text-slate-400">Slot:</span>{" "}
                          {selectedEvent.schedule_slot ?? "Unassigned"}
                        </p>
                        <p>
                          <span className="text-slate-400">Conflicts:</span>{" "}
                          {selectedEvent.degree}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="space-y-5 p-4 sm:p-6">
                  {groupedEvents.length === 0 ? (
                    <p className="text-slate-400">
                      No saved schedule yet. An admin can generate one.
                    </p>
                  ) : (
                    groupedEvents.map(([slot, slotEvents]) => (
                      <section
                        key={slot}
                        className="overflow-hidden rounded-lg border border-slate-800"
                      >
                        <div
                          className="flex items-center justify-between px-4 py-3"
                          style={{
                            borderLeft: `5px solid ${
                              slot === "Unassigned"
                                ? "#94a3b8"
                                : slotColor(Number(slot))
                            }`,
                            backgroundColor: "#0f172a",
                          }}
                        >
                          <h2 className="font-semibold">
                            {slot === "Unassigned"
                              ? "Unassigned Events"
                              : `Time Slot ${slot}`}
                          </h2>
                          <span className="text-sm text-slate-400">
                            {slotEvents.length} event(s)
                          </span>
                        </div>

                        <div className="divide-y divide-slate-800">
                          {slotEvents.map((event) => (
                            <article
                              key={event.id || event.match_id}
                              className="flex flex-col gap-2 p-4 sm:flex-row sm:items-center sm:justify-between"
                            >
                              <div>
                                <p className="font-medium">
                                  #{event.match_number} — {event.discipline}{" "}
                                  {event.event_format}
                                </p>
                                <p className="mt-1 text-sm text-slate-400">
                                  {event.gender} · {event.category}
                                </p>
                              </div>

                              <div className="text-sm text-slate-300">
                                {event.duration_minutes != null
                                  ? `${event.duration_minutes} min`
                                  : "No duration"}
                              </div>
                            </article>
                          ))}
                        </div>
                      </section>
                    ))
                  )}
                </div>
              )}
            </section>
          </>
        )}
      </div>
    </main>
  );
}

function StatCard({ label, value }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4 sm:p-5">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-bold">{value}</p>
    </div>
  );
}
