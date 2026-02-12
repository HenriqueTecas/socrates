'use client';

import { AlertTriangle } from 'lucide-react';
import type { Tension } from '@/lib/types';

interface TensionCardProps {
  tension: Tension;
}

export function TensionCard({ tension }: TensionCardProps) {
  return (
    <div className="p-4 border border-amber-200 bg-amber-50 rounded-lg">
      <div className="flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
        <div>
          <p className="font-medium text-amber-900">{tension.tension}</p>
          {tension.locations.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-2">
              {tension.locations.map((location, i) => (
                <span
                  key={i}
                  className="text-xs px-2 py-0.5 bg-amber-100 text-amber-700 rounded"
                >
                  {location}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
