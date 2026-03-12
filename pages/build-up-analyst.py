import streamlit as st

from utils.page_components import add_common_page_elements
from classes.data_source import TeamStats
from classes.visual import DistributionPlot
from classes.chat import TeamChat


def main():
    sidebar_container = add_common_page_elements()

    st.title("Build-up Analyst")
    st.write("Team build-up profiling using tournament-level metrics.")

    # --- Config: metrics ---
    metrics = [
        "progression_pct_final_2thirds",
        "progression_pct_final_third",
        "turnover_pct_own_third",
        "opp_xg_per90_from_buildup",
        "opp_box_entries_per90_from_buildup",
    ]

    negative_metrics = [
        "turnover_pct_own_third",
        "opp_xg_per90_from_buildup",
        "opp_box_entries_per90_from_buildup",
    ]

    # --- Load data ---
    teams_all = TeamStats(csv_path="data/build_up/teams.csv")
    teams_all.calculate_statistics(metrics=metrics, negative_metrics=negative_metrics)

    # --- Sidebar ---
    with st.sidebar:
        st.subheader("Team selection")
        selected_team = st.selectbox(
            "Select team",
            options=teams_all.df["team"].unique(),
            index=0,
        )

    # --- Create datapoint ---
    team = teams_all.to_data_point_by_team(selected_team)

    # --- Plot ---
    plot = DistributionPlot(
        columns=metrics,
        labels=["Worse", "Average", "Better"],
        plot_type="default",
    )

    plot.add_title(
        title=f"Build-up profile: {team.name}",
        subtitle="Compared to other teams in the dataset (z-scores)",
    )

    plot.add_players(players=teams_all, metrics=metrics)
    plot.add_player(player=team, n_group=len(teams_all.df), metrics=metrics)

    plot.show()

    # --- Chat ---
    chat_state_hash = f"build_up::{team.name}"
    chat = TeamChat(chat_state_hash=chat_state_hash, team=team, teams=teams_all)

    if len(chat.messages_to_display) == 0:
        chat.add_message(
            f"Ask me about {team.name}'s build-up profile. "
            f"I can explain what the metrics mean and what they imply."
        )
    chat.get_input()
    chat.display_messages()
    chat.save_state()


if __name__ == "__main__":
    main()