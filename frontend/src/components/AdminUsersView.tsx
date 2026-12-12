import { useEffect, useState } from "react";

import { downloadPublicTimetableCsv, fetchUsers, updateUserRole } from "../api/client";
import type { NetworkResponse, UserResponse, UserRole } from "../types/api";

interface AdminUsersViewProps {
  network?: NetworkResponse;
}

function downloadText(filename: string, contents: string, contentType: string) {
  const blob = new Blob([contents], { type: contentType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export function AdminUsersView({ network }: AdminUsersViewProps) {
  const [users, setUsers] = useState<UserResponse[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [exportingCsv, setExportingCsv] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    void fetchUsers(controller.signal)
      .then(setUsers)
      .catch((cause: unknown) => setError(cause instanceof Error ? cause.message : "Could not load accounts."))
      .finally(() => setLoading(false));
    return () => controller.abort();
  }, [refreshKey]);

  const filteredUsers = users.filter((user) =>
    (user.display_name + " " + user.email).toLowerCase().includes(search.toLowerCase()),
  );
  const viewerCount = users.filter((user) => user.role === "viewer").length;
  const adminCount = users.filter((user) => user.role === "admin").length;

  function exportNetworkJson() {
    if (!network) return;
    downloadText(
      "railmind-public-network.json",
      JSON.stringify({
        data_scope: "dated public timetable snapshot with illustrative model links",
        live_running_status: false,
        exported_at: new Date().toISOString(),
        network,
      }, null, 2),
      "application/json",
    );
  }

  async function exportTimetableCsv() {
    if (!network) return;
    setExportingCsv(true);
    setError(null);
    try {
      const blob = await downloadPublicTimetableCsv();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "railmind-national-timetable.csv";
      anchor.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not export the timetable.");
    } finally {
      setExportingCsv(false);
    }
  }

  async function changeRole(userId: number, role: UserRole) {
    setError(null);
    try {
      const updated = await updateUserRole(userId, role);
      setUsers((current) => current.map((user) => user.id === updated.id ? updated : user));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not update this role.");
    }
  }

  return (
    <div className="view-stack">
      <section className="card">
        <div className="card-header">
          <div>
            <p className="eyebrow">PRIVATE ADMIN WORKSPACE</p>
            <h2>Operations & access console</h2>
            <p className="card-subtitle">Account roles and portfolio data tools. Railway schedules remain read-only; no operational controls are connected.</p>
          </div>
          <span className="badge badge-role">Admin only</span>
        </div>
        <div className="admin-tool-grid">
          <div className="admin-tool-card"><span>Station records</span><strong>{network?.catalog.station_count.toLocaleString() ?? "—"}</strong><small>National public snapshot</small></div>
          <div className="admin-tool-card"><span>Train schedules</span><strong>{network?.catalog.train_schedule_count.toLocaleString() ?? "—"}</strong><small>Full searchable timetable</small></div>
          <div className="admin-tool-card"><span>Modeled links</span><strong>{network?.catalog.model_link_count.toLocaleString() ?? "—"}</strong><small>Illustrative graph edges</small></div>
          <div className="admin-tool-card"><span>Local accounts</span><strong>{users.length}</strong><small>{users.filter((user) => user.is_active).length} active accounts</small></div>
        </div>
        <div className="admin-toolbar" style={{ marginTop: "1rem" }}>
          <button type="button" className="btn-secondary" disabled={!network} onClick={exportNetworkJson}>Export map + simulation JSON</button>
          <button type="button" className="btn-secondary" disabled={!network || exportingCsv} onClick={() => void exportTimetableCsv()}>{exportingCsv ? "Preparing CSV…" : "Export full timetable CSV"}</button>
          <button type="button" className="btn-secondary" disabled={loading} onClick={() => { setLoading(true); setRefreshKey((value) => value + 1); }}>Refresh accounts</button>
        </div>
        <p className="muted-note">The map export includes all imported station/link records and the bounded simulation set. The full CSV streams every imported train schedule and stop; both exclude user emails, password hashes, and tokens.</p>
      </section>
      <section className="card">
        <div className="card-header">
          <div>
            <p className="eyebrow">ACCOUNT MANAGEMENT</p>
            <h2>People & access</h2>
            <p className="card-subtitle">Only an admin can change a role. The project data is still read-only.</p>
          </div>
          <span className="badge badge-role">{users.length} accounts</span>
        </div>
        {!loading ? <div className="role-summary-row"><span>Viewers <strong>{viewerCount}</strong></span><span>Admins <strong>{adminCount}</strong></span></div> : null}
        {error ? <div className="state-box state-error" role="alert">{error}</div> : null}
        {loading ? <div className="state-box state-loading">Loading accounts…</div> : (
          <>
          <div className="admin-toolbar" style={{ margin: "0.8rem 0" }}>
            <input aria-label="Search accounts" placeholder="Search name or email" value={search} onChange={(event) => setSearch(event.target.value)} />
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Person</th><th>Email</th><th>Role</th><th>Joined</th></tr></thead>
              <tbody>
                {filteredUsers.map((user) => (
                  <tr key={user.id}>
                    <td>{user.display_name}</td>
                    <td>{user.email}</td>
                    <td>
                      <label className="sr-only" htmlFor={`role-${user.id}`}>Role for {user.display_name}</label>
                      <select id={`role-${user.id}`} value={user.role} onChange={(event) => void changeRole(user.id, event.target.value as UserRole)}>
                        <option value="viewer">Viewer</option>
                        <option value="admin">Admin</option>
                      </select>
                    </td>
                    <td>{new Date(user.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          </>
        )}
        <p className="muted-note">Admins can run temporary what-if scenarios and manage accounts. Viewers can explore the catalogue and fixed examples. No account can edit the published timetable or control railway systems.</p>
      </section>
    </div>
  );
}
