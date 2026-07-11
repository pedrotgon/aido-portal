import React from 'react';
import { AppSettings, ProcessingMode } from '../types';
import Button from './Button';

interface SettingsPageProps {
  settings: AppSettings;
  onSave: (newSettings: AppSettings) => void;
}

const SettingsPage: React.FC<SettingsPageProps> = ({ settings, onSave }) => {
  const handleChange = (key: keyof AppSettings, value: any) => {
    onSave({ ...settings, [key]: value });
  };

  return (
    <div className="flex-1 p-8 overflow-y-auto bg-[#F4F7F9]">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-light text-[#1C1C1C] mb-1">Configurações</h2>
        <p className="text-sm text-gray-500 mb-8">Personalize o comportamento do assistente e da interface.</p>

        <div className="space-y-6">
          {/* Automation Section */}
          <div className="bg-white border border-gray-200 rounded-sm shadow-sm overflow-hidden">
            <div className="bg-gray-50 px-6 py-3 border-b border-gray-200">
              <h3 className="text-xs font-bold uppercase tracking-widest text-gray-600">Automação de Pipeline</h3>
            </div>
            <div className="p-6 space-y-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-[#1C1C1C]">Download Automático do Manual</p>
                  <p className="text-xs text-gray-500">Baixar o arquivo DOCX automaticamente assim que o pipeline terminar.</p>
                </div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input 
                    type="checkbox" 
                    className="sr-only peer"
                    checked={settings.autoDownloadManual}
                    onChange={(e) => handleChange('autoDownloadManual', e.target.checked)}
                  />
                  <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[#005691]"></div>
                </label>
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-[#1C1C1C]">Download Automático da Transcrição</p>
                  <p className="text-xs text-gray-500">Salvar o log de texto bruto (Whisper) localmente.</p>
                </div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input 
                    type="checkbox" 
                    className="sr-only peer"
                    checked={settings.autoDownloadTranscript}
                    onChange={(e) => handleChange('autoDownloadTranscript', e.target.checked)}
                  />
                  <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[#005691]"></div>
                </label>
              </div>
            </div>
          </div>

          {/* AI Models Section */}
          <div className="bg-white border border-gray-200 rounded-sm shadow-sm overflow-hidden">
            <div className="bg-gray-50 px-6 py-3 border-b border-gray-200">
              <h3 className="text-xs font-bold uppercase tracking-widest text-gray-600">Inteligência Artificial</h3>
            </div>
            <div className="p-6 space-y-6">
              <div>
                <label className="block text-sm font-medium text-[#1C1C1C] mb-2">Modelo do Agente Principal</label>
                <select 
                  value={settings.agentModel}
                  onChange={(e) => handleChange('agentModel', e.target.value)}
                  className="block w-full text-sm text-gray-800 border border-gray-300 rounded-sm p-2.5 focus:ring-1 focus:ring-[#005691] outline-none bg-white"
                >
                  <option value={ProcessingMode.DEEP}>Gemini 3.5 Flash (Raciocínio Profundo)</option>
                  <option value={ProcessingMode.FAST}>Gemini 3.1 Flash Lite (Alta Velocidade)</option>
                </select>
                <p className="text-xs text-gray-500 mt-2">
                  O modelo de raciocínio gera documentos mais detalhados, mas pode levar mais tempo.
                </p>
              </div>
              <div>
                <label className="block text-sm font-medium text-[#1C1C1C] mb-2">Modelo de Transcrição Local</label>
                <select
                  value={settings.transcriptionModel}
                  onChange={(e) => handleChange('transcriptionModel', e.target.value)}
                  className="block w-full text-sm text-gray-800 border border-gray-300 rounded-sm p-2.5 focus:ring-1 focus:ring-[#005691] outline-none bg-white"
                >
                  <option value="granite-plus-speakers">Granite Speech Plus (separar falantes)</option>
                  <option value="granite-plus-timestamps">Granite Speech Plus (timestamps por palavra)</option>
                  <option value="granite">Granite Speech normal (maior fidelidade textual)</option>
                  <option value="faster-whisper">Faster Whisper Small (compatibilidade)</option>
                </select>
                <p className="text-xs text-gray-500 mt-2">
                  O Plus prioriza reuniões; o normal preserva pontuação e capitalização.
                </p>
              </div>
            </div>
          </div>

          {/* Appearance Section */}
          <div className="bg-white border border-gray-200 rounded-sm shadow-sm overflow-hidden">
            <div className="bg-gray-50 px-6 py-3 border-b border-gray-200">
              <h3 className="text-xs font-bold uppercase tracking-widest text-gray-600">Aparência</h3>
            </div>
            <div className="p-6">
              <div className="flex items-center justify-between opacity-50 cursor-not-allowed" title="Em desenvolvimento">
                <div>
                  <p className="text-sm font-medium text-[#1C1C1C]">Modo Escuro</p>
                  <p className="text-xs text-gray-500">Alternar entre tema claro (padrão Bosch) e escuro.</p>
                </div>
                <label className="relative inline-flex items-center">
                  <input 
                    type="checkbox" 
                    className="sr-only peer"
                    checked={settings.themeMode === 'dark'}
                    disabled
                  />
                  <div className="w-11 h-6 bg-gray-200 rounded-full after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 peer-checked:bg-gray-400"></div>
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
