#ifndef DAYSTATS_H
#define DAYSTATS_H

#include <QString>
#include <QDate>
#include <QDateTime>
#include <QList>

struct TopKeyEntry {
    QString name;
    int count;
    double freq;
};

struct DayStats {
    QDateTime dateTime;
    int keyTotal;
    int keys;
    QList<TopKeyEntry> topKeys;
    int mouseTotal;
    int lCnt;
    double lFreq;
    int rCnt;
    double rFreq;
    int mCnt;
    double mFreq;

    DayStats()
        : keyTotal(0), keys(0), mouseTotal(0),
          lCnt(0), lFreq(0), rCnt(0), rFreq(0), mCnt(0), mFreq(0) {}

    QDate date() const { return dateTime.date(); }

    static QString sheetName(const QDate &d) {
        return d.toString("yyyy-MM");
    }
};

#endif // DAYSTATS_H
