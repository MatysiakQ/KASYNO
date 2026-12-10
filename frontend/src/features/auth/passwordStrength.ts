import { ZxcvbnFactory } from '@zxcvbn-ts/core'
import * as commonLanguage from '@zxcvbn-ts/language-common'
import * as polishLanguage from '@zxcvbn-ts/language-pl'

export interface PasswordStrengthResult {
  score: 0 | 1 | 2 | 3 | 4
  warning: string | null
  suggestions: string[]
}

const zxcvbn = new ZxcvbnFactory({
  translations: polishLanguage.translations,
  graphs: commonLanguage.adjacencyGraphs,
  dictionary: {
    ...commonLanguage.dictionary,
    ...polishLanguage.dictionary,
    userInputs: ['kasyno'],
  },
  useLevenshteinDistance: true,
})

export function checkPasswordStrength(
  password: string,
  userInputs: string[] = [],
): PasswordStrengthResult {
  const { score, feedback } = zxcvbn.check(password, userInputs)
  return {
    score,
    warning: feedback.warning,
    suggestions: feedback.suggestions,
  }
}
