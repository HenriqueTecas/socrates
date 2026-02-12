'use client';

import { useState } from 'react';
import { ChevronDown, ChevronUp, AlertTriangle, CheckCircle, MinusCircle } from 'lucide-react';
import type { KeyArgument } from '@/lib/types';
import { clsx } from 'clsx';

interface ArgumentCardProps {
  argument: KeyArgument;
}

const strengthConfig = {
  strong: {
    icon: CheckCircle,
    color: 'text-green-600',
    bgColor: 'bg-green-100',
    label: 'Strong',
  },
  moderate: {
    icon: MinusCircle,
    color: 'text-yellow-600',
    bgColor: 'bg-yellow-100',
    label: 'Moderate',
  },
  weak: {
    icon: AlertTriangle,
    color: 'text-red-600',
    bgColor: 'bg-red-100',
    label: 'Weak',
  },
};

export function ArgumentCard({ argument }: ArgumentCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const config = strengthConfig[argument.strength];
  const Icon = config.icon;

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full p-4 flex items-start gap-3 hover:bg-gray-50 transition-colors text-left"
      >
        <div className={clsx('p-1.5 rounded', config.bgColor)}>
          <Icon className={clsx('w-4 h-4', config.color)} />
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className={clsx('text-xs font-medium px-2 py-0.5 rounded', config.bgColor, config.color)}>
              {config.label}
            </span>
          </div>
          <p className="font-medium text-gray-900">{argument.claim}</p>
        </div>

        {isExpanded ? (
          <ChevronUp className="w-5 h-5 text-gray-400 flex-shrink-0" />
        ) : (
          <ChevronDown className="w-5 h-5 text-gray-400 flex-shrink-0" />
        )}
      </button>

      {isExpanded && (
        <div className="px-4 pb-4 border-t border-gray-100">
          <div className="pt-4 space-y-4">
            <div>
              <h4 className="text-sm font-medium text-gray-500 mb-1">Evidence</h4>
              <p className="text-gray-700">{argument.evidence_summary}</p>
            </div>

            {argument.counterarguments.length > 0 && (
              <div>
                <h4 className="text-sm font-medium text-gray-500 mb-2">
                  Counterarguments
                </h4>
                <ul className="space-y-2">
                  {argument.counterarguments.map((counter, i) => (
                    <li
                      key={i}
                      className="flex items-start gap-2 text-gray-700"
                    >
                      <span className="text-gray-400">•</span>
                      {counter}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {argument.page_references.length > 0 && (
              <div className="flex items-center gap-2 text-sm text-gray-500">
                <span>Pages:</span>
                {argument.page_references.map((page) => (
                  <span
                    key={page}
                    className="px-2 py-0.5 bg-gray-100 rounded"
                  >
                    {page}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
