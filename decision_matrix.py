import numpy as np
import pandas as pd

def solve_decision_matrix(
    scores_df: pd.DataFrame, weights: list
) -> pd.DataFrame:
  result_df = scores_df.copy()

  if result_df.columns[0] != 'Alternative':
    result_df.rename(columns={result_df.columns[0]: 'Alternative'}, inplace=True)

  criteria_cols = result_df.columns[1:]

  if len(weights) != len(criteria_cols):
    raise ValueError(
        f'  ({len(weights)})    '
        f' ({len(criteria_cols)})!'
    )

  scores_matrix = result_df[criteria_cols].astype(float)
  weights_array = np.array(weights, dtype=float)

  result_df['Total_Score'] = scores_matrix.dot(weights_array)

  if (result_df['Total_Score'] % 1 == 0).all():
    result_df['Total_Score'] = result_df['Total_Score'].astype(int)

  result_df = result_df.sort_values(
      by='Total_Score', ascending=False
  ).reset_index(drop=True)
  result_df['Rank'] = result_df['Total_Score'].rank(
      ascending=False, method='min'
  ).astype(int)

  return result_df


if __name__ == '__main__':
  data = {
      'Alternative': [
          'Nile Delta Yarns (S1)',
          'Alexandria Spinning Co. (S2)',
          'Delta Cotton Traders (S3)',
          'Cairo Fibers (S4)',
      ],
      'Quality': [1, 4, 3, 5],
      'Cost': [5, 1, 4, 3],
      'Payment terms': [5, 2, 1, 1],
      'Reliability': [2, 3, 4, 4],
      'Location': [1, 3, 2, 4],
  }

  sample_scores_df = pd.DataFrame(data)
  sample_weights = [5, 4, 3, 2, 1]

  final_ranking = solve_decision_matrix(sample_scores_df, sample_weights)

  print(' Nile Textiles ')
  print(final_ranking[['Rank', 'Alternative', 'Total_Score']])