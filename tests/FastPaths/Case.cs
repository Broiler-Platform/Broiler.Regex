// SPDX-FileCopyrightText: 2026 Broiler Platform contributors
// SPDX-License-Identifier: Apache-2.0

using System;
using System.Globalization;
using System.IO;
using System.Text;

namespace Broiler.Regex.FastPaths;

/// <summary>One case of the population: an acceptance case or an exec at a lastIndex.</summary>
internal sealed record Case(string Id, bool IsExec, string Pattern, string Flags, string Subject, int LastIndex, string Policy);

/// <summary>The reader of the population <c>scripts/fast-paths/generate_population.py</c> writes.</summary>
internal static class PopulationReader
{
    internal static Case Parse(string line)
    {
        var f = line.Split('\t');
        if (f.Length != 7)
            throw new InvalidDataException("a population line of " + f.Length + " fields: " + line[..Math.Min(80, line.Length)]);
        var isExec = f[1] == "exec";
        return new Case(f[0], isExec, Decode(f[2]), f[3] == "." ? "" : f[3], isExec ? Decode(f[4]) : "",
            isExec ? int.Parse(f[5], NumberStyles.None, CultureInfo.InvariantCulture) : 0, f[6]);
    }

    /// <summary>The population's string notation (scripts/fast-paths/population_format.py).</summary>
    internal static string Decode(string field)
    {
        if (field == ".")
            return "";
        var builder = new StringBuilder();
        foreach (var segment in field.Split('+'))
        {
            var star = segment.IndexOf('*', StringComparison.Ordinal);
            var body = star < 0 ? segment : segment[..star];
            var repeat = star < 0 ? 1 : int.Parse(segment.AsSpan(star + 1), NumberStyles.None, CultureInfo.InvariantCulture);
            var units = new char[body.Length / 4];
            for (var k = 0; k < units.Length; k++)
                units[k] = (char)int.Parse(body.AsSpan(k * 4, 4), NumberStyles.AllowHexSpecifier, CultureInfo.InvariantCulture);
            for (var r = 0; r < repeat; r++)
                builder.Append(units);
        }

        return builder.ToString();
    }
}
