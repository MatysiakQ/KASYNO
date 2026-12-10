import { describe, expect, it } from 'vitest'
import { checkPasswordStrength } from './passwordStrength'

describe('password strength', () => {
  it('scores common passwords lower than unpredictable passwords', () => {
    const commonPassword = checkPasswordStrength('password123')
    const unpredictablePassword = checkPasswordStrength('tV8#rN6!mQ3@xP9$')

    expect(commonPassword.score).toBeLessThan(unpredictablePassword.score)
  })

  it('returns feedback for a guessable password', () => {
    const result = checkPasswordStrength('password123')

    expect(result.warning ?? result.suggestions[0]).toBeTruthy()
    expect(result.warning).toContain('hasło')
  })
})
