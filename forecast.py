"""Daily seven-day forecasts from an immutable Open-Meteo snapshot."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.statespace.sarimax import SARIMAX

ROOT = Path(__file__).resolve().parent
HORIZON = 7
MODELS = ("Persistence", "Climatology", "ARIMA", "SARIMA")


def load_temperature():
    raw = json.loads((ROOT / "data/era5_land.json").read_text(encoding="utf-8"))
    if raw["timezone"] != "Asia/Ho_Chi_Minh" or raw["daily_units"]["temperature_2m_mean"] != "°C":
        raise ValueError("Unexpected timezone or units")
    daily = raw["daily"]
    dates = pd.DatetimeIndex(daily["time"])
    y = pd.Series(daily["temperature_2m_mean"], index=dates, dtype=float, name="temperature_c")
    if not dates.equals(pd.date_range(dates[0], dates[-1])) or not np.isfinite(y).all():
        raise ValueError("Unexpected gaps, duplicates or missing temperatures")
    return y.asfreq("D")


def fourier(dates):
    days = (dates - pd.Timestamp("2000-01-01")).days.to_numpy()
    angle = 2 * np.pi * days / 365.2425
    return pd.DataFrame({"sin": np.sin(angle), "cos": np.cos(angle)}, index=dates)


def predict(train, dates, model):
    if model == "Persistence":
        return np.repeat(train.iloc[-1], len(dates)), None
    if model == "Climatology":
        profile = train.groupby(train.index.strftime("%m-%d")).mean()
        return profile.reindex(dates.strftime("%m-%d")).to_numpy(), None
    seasonal = (1, 0, 0, 7) if model == "SARIMA" else (0, 0, 0, 0)
    fit = SARIMAX(train, exog=fourier(train.index), order=(1, 0, 1),
                  seasonal_order=seasonal, trend="c").fit(disp=False, maxiter=150)
    if not fit.mle_retvals["converged"]:
        raise RuntimeError(f"{model} failed to converge at {train.index[-1].date()}")
    return fit.get_forecast(len(dates), exog=fourier(dates)).predicted_mean.to_numpy(), fit


def backtest(y, origins, models):
    records = []
    for origin in origins:
        train = y.loc[:origin].tail(1096)
        dates = pd.date_range(origin + pd.Timedelta(days=1), periods=HORIZON)
        for model in models:
            values, _ = predict(train, dates, model)
            for lead, (date, value) in enumerate(zip(dates, values), 1):
                records.append((origin, date, model, lead, value, y.at[date]))
    return pd.DataFrame(records, columns=["origin", "date", "model", "lead", "prediction_c", "actual_c"])


def score(log, keys):
    error = log.prediction_c - log.actual_c
    result = log.assign(mae_c=error.abs(), rmse_c=error ** 2).groupby(keys)[["mae_c", "rmse_c"]].mean()
    result["rmse_c"] = np.sqrt(result["rmse_c"])
    return result.sort_values("mae_c")


def main():
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    y = load_temperature()
    y.to_csv(reports / "daily.csv")
    validation = backtest(y, pd.date_range("2024-01-01", "2025-12-24", freq="28D"), MODELS)
    ranking = score(validation, "model")
    chosen = ranking.index[0]
    holdout = backtest(y, pd.date_range("2026-01-01", y.index[-1] - pd.Timedelta(days=7), freq="14D"),
                       list(dict.fromkeys([chosen, "Persistence", "Climatology"])))
    ranking.to_csv(reports / "selection.csv")
    score(holdout, "model").to_csv(reports / "holdout.csv")
    score(holdout, ["model", "lead"]).sort_index().to_csv(reports / "holdout_by_lead.csv")
    validation.to_csv(reports / "validation_predictions.csv", index=False)
    holdout.to_csv(reports / "holdout_predictions.csv", index=False)
    dates = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=HORIZON)
    values, fit = predict(y.tail(1096), dates, chosen)
    pd.Series(values, index=dates.rename("date"), name="prediction_c").to_csv(reports / "forecast.csv")
    # Kiểm tra phần dư của mô hình mùa vụ, ngay cả khi mô hình này không đứng đầu.
    if chosen != "SARIMA":
        _, fit = predict(y.tail(1096), dates, "SARIMA")
    acorr_ljungbox(fit.resid.iloc[14:], lags=[7, 14, 21], model_df=3, return_df=True).to_csv(
        reports / "sarima_ljung_box.csv"
    )
    history = y.tail(35)
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    ax.plot(history.index, history, color="#17385D", label="ERA5-Land")
    ax.plot([history.index[-1], *dates], [history.iloc[-1], *values], "o--",
            color="#AC4018", label=chosen)
    ax.axvline(history.index[-1], color=".6", linewidth=1)
    ax.set(ylabel="Nhiệt độ trung bình (°C)", title="TP.HCM · Bảy ngày sau mốc dữ liệu 30/11/2026")
    ax.legend(frameon=False)
    ax.grid(alpha=.2)
    fig.autofmt_xdate()
    fig.savefig(reports / "forecast.png", dpi=160)
    plt.close(fig)
    print(f"{len(y)} observations; {validation.origin.nunique()} validation origins; "
          f"{holdout.origin.nunique()} holdout origins; selected: {chosen}")
    print(ranking.round(3))
    print(score(holdout, "model").round(3))


if __name__ == "__main__":
    main()

