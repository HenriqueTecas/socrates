'use client';

import { useState } from 'react';
import {
  Target,
  Lightbulb,
  AlertTriangle,
  BookOpen,
  Brain,
  Sparkles,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import type { IntellectualFramework } from '@/lib/types';
import { ArgumentCard } from './ArgumentCard';
import { TensionCard } from './TensionCard';
import { clsx } from 'clsx';

interface FrameworkViewProps {
  framework: IntellectualFramework;
}

interface SectionProps {
  title: string;
  icon: React.ReactNode;
  children: React.ReactNode;
  defaultExpanded?: boolean;
}

function Section({ title, icon, children, defaultExpanded = false }: SectionProps) {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full p-4 flex items-center justify-between bg-gray-50 hover:bg-gray-100 transition-colors"
      >
        <div className="flex items-center gap-2">
          {icon}
          <h3 className="font-semibold text-gray-900">{title}</h3>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-5 h-5 text-gray-400" />
        ) : (
          <ChevronDown className="w-5 h-5 text-gray-400" />
        )}
      </button>

      {isExpanded && (
        <div className="p-4 border-t border-gray-200">{children}</div>
      )}
    </div>
  );
}

export function FrameworkView({ framework }: FrameworkViewProps) {
  return (
    <div className="space-y-4">
      {/* Central Thesis */}
      <div className="p-6 bg-gradient-to-r from-socrates-gold/10 to-socrates-gold/5 border border-socrates-gold/20 rounded-xl">
        <div className="flex items-start gap-3">
          <Target className="w-6 h-6 text-socrates-gold flex-shrink-0" />
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Central Thesis</h3>
            <p className="text-lg text-gray-800">{framework.central_thesis.statement}</p>
            <div className="mt-3 flex items-center gap-4 text-sm text-gray-600">
              <span>
                Confidence: {(framework.central_thesis.confidence * 100).toFixed(0)}%
              </span>
              {framework.central_thesis.supporting_chapters.length > 0 && (
                <span>
                  Supporting: {framework.central_thesis.supporting_chapters.join(', ')}
                </span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Key Arguments */}
      <Section
        title="Key Arguments"
        icon={<Lightbulb className="w-5 h-5 text-primary-600" />}
        defaultExpanded
      >
        <div className="space-y-3">
          {framework.key_arguments.map((argument) => (
            <ArgumentCard key={argument.id} argument={argument} />
          ))}
        </div>
      </Section>

      {/* Worldview Assumptions */}
      {framework.worldview_assumptions && framework.worldview_assumptions.length > 0 && (
        <Section
          title="Worldview Assumptions"
          icon={<Brain className="w-5 h-5 text-purple-600" />}
        >
          <div className="space-y-3">
            {framework.worldview_assumptions.map((assumption, i) => (
              <div
                key={i}
                className={clsx(
                  'p-3 rounded-lg',
                  assumption.explicit ? 'bg-blue-50' : 'bg-gray-50'
                )}
              >
                <div className="flex items-start gap-2">
                  <span
                    className={clsx(
                      'text-xs px-2 py-0.5 rounded',
                      assumption.explicit
                        ? 'bg-blue-100 text-blue-700'
                        : 'bg-gray-200 text-gray-600'
                    )}
                  >
                    {assumption.explicit ? 'Explicit' : 'Implicit'}
                  </span>
                </div>
                <p className="mt-2 font-medium text-gray-900">{assumption.assumption}</p>
                <p className="mt-1 text-sm text-gray-600">{assumption.implications}</p>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Tensions & Contradictions */}
      {framework.tensions_contradictions && framework.tensions_contradictions.length > 0 && (
        <Section
          title="Tensions & Contradictions"
          icon={<AlertTriangle className="w-5 h-5 text-amber-600" />}
        >
          <div className="space-y-3">
            {framework.tensions_contradictions.map((tension, i) => (
              <TensionCard key={i} tension={tension} />
            ))}
          </div>
        </Section>
      )}

      {/* Unique Contributions */}
      {framework.unique_contributions && framework.unique_contributions.length > 0 && (
        <Section
          title="Unique Contributions"
          icon={<Sparkles className="w-5 h-5 text-green-600" />}
        >
          <ul className="space-y-2">
            {framework.unique_contributions.map((contribution, i) => (
              <li
                key={i}
                className="flex items-start gap-2 p-3 bg-green-50 rounded-lg"
              >
                <Sparkles className="w-4 h-4 text-green-600 flex-shrink-0 mt-0.5" />
                <span className="text-gray-700">{contribution}</span>
              </li>
            ))}
          </ul>
        </Section>
      )}

      {/* Philosophical Positions */}
      {framework.philosophical_positions && (
        <Section
          title="Philosophical Positions"
          icon={<BookOpen className="w-5 h-5 text-indigo-600" />}
        >
          <div className="grid gap-3 md:grid-cols-2">
            {Object.entries(framework.philosophical_positions)
              .filter(([_, value]) => value)
              .map(([key, value]) => (
                <div key={key} className="p-3 bg-indigo-50 rounded-lg">
                  <h4 className="text-sm font-medium text-indigo-700 capitalize mb-1">
                    {key.replace('_', ' ')}
                  </h4>
                  <p className="text-gray-700">{value}</p>
                </div>
              ))}
          </div>
        </Section>
      )}

      {/* Key Vocabulary */}
      {framework.key_vocabulary && framework.key_vocabulary.length > 0 && (
        <Section
          title="Key Vocabulary"
          icon={<BookOpen className="w-5 h-5 text-gray-600" />}
        >
          <div className="space-y-3">
            {framework.key_vocabulary.map((term, i) => (
              <div key={i} className="p-3 bg-gray-50 rounded-lg">
                <h4 className="font-semibold text-gray-900">{term.term}</h4>
                <p className="text-gray-700 mt-1">{term.definition}</p>
                <p className="text-sm text-gray-500 mt-1 italic">{term.significance}</p>
              </div>
            ))}
          </div>
        </Section>
      )}
    </div>
  );
}
