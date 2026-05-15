#include "xlsxmanager.h"
#include "xlsxdocument.h"
#include <QFile>
#include <QDir>
#include <QCoreApplication>
#include <algorithm>
#include <memory>

using namespace QXlsx;

static const QStringList HEADERS = {
    "Date", "KeyTotal", "Keys",
    "Top1", "Top1Cnt", "Top1Freq",
    "Top2", "Top2Cnt", "Top2Freq",
    "Top3", "Top3Cnt", "Top3Freq",
    "Top4", "Top4Cnt", "Top4Freq",
    "Top5", "Top5Cnt", "Top5Freq",
    "Top6", "Top6Cnt", "Top6Freq",
    "Top7", "Top7Cnt", "Top7Freq",
    "Top8", "Top8Cnt", "Top8Freq",
    "Top9", "Top9Cnt", "Top9Freq",
    "Top10", "Top10Cnt", "Top10Freq",
    "MouseTotal", "LCnt", "LFreq", "RCnt", "RFreq", "MCnt", "MFreq"
};

static int topKeyCol(int i) { return 4 + i * 3; }
static int topKeyCntCol(int i) { return 5 + i * 3; }
static int topKeyFreqCol(int i) { return 6 + i * 3; }

XlsxManager::XlsxManager(QObject *parent) : QObject(parent)
{
    m_filePath = QCoreApplication::applicationDirPath() + "/keystat.xlsx";
}

QList<DayStats> XlsxManager::loadRecentDays(int days)
{
    QList<DayStats> result;

    if (!QFile::exists(m_filePath))
        return result;

    Document doc(m_filePath);
    if (!doc.load())
        return result;

    QDate cutoff = QDate::currentDate().addDays(-days + 1);

    for (const QString &sheetName : doc.sheetNames()) {
        doc.selectSheet(sheetName);

        int row = 2;
        while (true) {
            auto dateCell = doc.cellAt(row, 1);
            if (!dateCell)
                break;

            QString dateStr = dateCell->value().toString();
            QDate d = QDate::fromString(dateStr, "yyyy-MM-dd");
            if (!d.isValid()) {
                row++;
                continue;
            }

            if (d < cutoff) {
                row++;
                continue;
            }

            DayStats stats;
            stats.date = d;

            auto readInt = [&](int col) -> int {
                auto c = doc.cellAt(row, col);
                return c ? c->value().toInt() : 0;
            };
            auto readDouble = [&](int col) -> double {
                auto c = doc.cellAt(row, col);
                return c ? c->value().toDouble() : 0.0;
            };
            auto readString = [&](int col) -> QString {
                auto c = doc.cellAt(row, col);
                return c ? c->value().toString() : QString();
            };

            stats.keyTotal = readInt(2);
            stats.keys = readInt(3);

            for (int i = 0; i < 10; i++) {
                TopKeyEntry entry;
                entry.name = readString(topKeyCol(i));
                entry.count = readInt(topKeyCntCol(i));
                entry.freq = readDouble(topKeyFreqCol(i));
                if (!entry.name.isEmpty())
                    stats.topKeys.append(entry);
            }

            stats.mouseTotal = readInt(34);
            stats.lCnt = readInt(35);
            stats.lFreq = readDouble(36);
            stats.rCnt = readInt(37);
            stats.rFreq = readDouble(38);
            stats.mCnt = readInt(39);
            stats.mFreq = readDouble(40);

            result.append(stats);
            row++;
        }
    }

    std::sort(result.begin(), result.end(), [](const DayStats &a, const DayStats &b) {
        return a.date < b.date;
    });

    return result;
}

bool XlsxManager::saveDay(const DayStats &stats)
{
    Document doc(m_filePath);

    QString sheet = DayStats::sheetName(stats.date);

    bool sheetExists = doc.sheetNames().contains(sheet);
    if (!sheetExists) {
        doc.addSheet(sheet);
    }
    doc.selectSheet(sheet);

    if (!sheetExists) {
        for (int i = 0; i < HEADERS.size(); i++) {
            doc.write(1, i + 1, HEADERS[i]);
        }
    }

    int targetRow = -1;
    int row = 2;
    while (true) {
        auto dateCell = doc.cellAt(row, 1);
        if (!dateCell)
            break;
        QString dateStr = dateCell->value().toString();
        if (dateStr == stats.date.toString("yyyy-MM-dd")) {
            targetRow = row;
            break;
        }
        row++;
    }

    if (targetRow < 0)
        targetRow = row;

    doc.write(targetRow, 1, stats.date.toString("yyyy-MM-dd"));
    doc.write(targetRow, 2, stats.keyTotal);
    doc.write(targetRow, 3, stats.keys);

    for (int i = 0; i < 10; i++) {
        if (i < stats.topKeys.size()) {
            doc.write(targetRow, topKeyCol(i), stats.topKeys[i].name);
            doc.write(targetRow, topKeyCntCol(i), stats.topKeys[i].count);
            doc.write(targetRow, topKeyFreqCol(i), stats.topKeys[i].freq);
        } else {
            doc.write(targetRow, topKeyCol(i), "");
            doc.write(targetRow, topKeyCntCol(i), 0);
            doc.write(targetRow, topKeyFreqCol(i), 0.0);
        }
    }

    doc.write(targetRow, 34, stats.mouseTotal);
    doc.write(targetRow, 35, stats.lCnt);
    doc.write(targetRow, 36, stats.lFreq);
    doc.write(targetRow, 37, stats.rCnt);
    doc.write(targetRow, 38, stats.rFreq);
    doc.write(targetRow, 39, stats.mCnt);
    doc.write(targetRow, 40, stats.mFreq);

    return doc.saveAs(m_filePath);
}
