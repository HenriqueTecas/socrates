'use client';

import { GitBranch, ChevronDown, Plus } from 'lucide-react';
import type { Branch } from '@/lib/types';
import { useState, useRef, useEffect } from 'react';
import { clsx } from 'clsx';

interface BranchSelectorProps {
  branches: Branch[];
  activeBranchId: string | null;
  onSwitchBranch: (branchId: string) => void;
}

export function BranchSelector({
  branches,
  activeBranchId,
  onSwitchBranch,
}: BranchSelectorProps) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  const activeBranch = branches.find((b) => b.id === activeBranchId);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  if (branches.length <= 1) {
    return null;
  }

  return (
    <div className="relative" ref={dropdownRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={clsx(
          'flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm transition-colors',
          'bg-gray-100 hover:bg-gray-200 text-gray-700'
        )}
      >
        <GitBranch className="w-4 h-4" />
        <span>{activeBranch?.name || 'main'}</span>
        <ChevronDown className={clsx('w-4 h-4 transition-transform', isOpen && 'rotate-180')} />
      </button>

      {isOpen && (
        <div className="absolute top-full left-0 mt-1 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-10">
          {branches.map((branch) => (
            <button
              key={branch.id}
              onClick={() => {
                onSwitchBranch(branch.id);
                setIsOpen(false);
              }}
              className={clsx(
                'w-full px-3 py-2 text-left text-sm flex items-center gap-2 hover:bg-gray-50',
                branch.id === activeBranchId && 'bg-primary-50 text-primary-700'
              )}
            >
              <GitBranch className="w-4 h-4" />
              <span>{branch.name || 'Unnamed branch'}</span>
              {branch.id === activeBranchId && (
                <span className="ml-auto text-xs text-primary-600">Active</span>
              )}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

interface CreateBranchDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateBranch: (name: string) => void;
}

export function CreateBranchDialog({
  isOpen,
  onClose,
  onCreateBranch,
}: CreateBranchDialogProps) {
  const [name, setName] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (name.trim()) {
      onCreateBranch(name.trim());
      setName('');
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl max-w-md w-full p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Create New Branch
        </h3>
        <p className="text-sm text-gray-600 mb-4">
          Create a new conversation branch to explore an alternative direction.
        </p>

        <form onSubmit={handleSubmit}>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Branch name (e.g., 'Exploring ethics')"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 mb-4"
            autoFocus
          />

          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!name.trim()}
              className={clsx(
                'px-4 py-2 rounded-lg text-white',
                name.trim()
                  ? 'bg-primary-600 hover:bg-primary-700'
                  : 'bg-gray-300 cursor-not-allowed'
              )}
            >
              Create Branch
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
