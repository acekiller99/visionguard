export default function HomePage() {
  return (
    <main className="flex flex-col items-center justify-center min-h-screen p-8">
      <h1 className="text-4xl font-bold mb-4">VisionGuard</h1>
      <p className="text-lg text-gray-600 mb-8">
        Visual Analysis Platform — CCTV / Webcam AI
      </p>
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4 max-w-3xl">
        <DashCard title="Cameras" href="/cameras" desc="Manage camera feeds" />
        <DashCard title="Events" href="/events" desc="View detection events" />
        <DashCard title="Analytics" href="/analytics" desc="Charts & heatmaps" />
        <DashCard title="Alerts" href="/alerts" desc="Alert rules & log" />
        <DashCard title="Recordings" href="/recordings" desc="Browse recordings" />
        <DashCard title="Settings" href="/settings" desc="System configuration" />
      </div>
    </main>
  );
}

function DashCard({ title, href, desc }: { title: string; href: string; desc: string }) {
  return (
    <a
      href={href}
      className="block p-6 bg-white rounded-lg shadow hover:shadow-md transition-shadow border"
    >
      <h2 className="text-xl font-semibold mb-1">{title}</h2>
      <p className="text-sm text-gray-500">{desc}</p>
    </a>
  );
}
