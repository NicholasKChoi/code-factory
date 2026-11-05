export type ManagerLabel = string | null

declare module 'claude-code' {
  interface PluginState {
    'code-factory': { manager: ManagerLabel }
  }
}
