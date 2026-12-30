using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Broiler.Regex.Engine;
using Xunit;

namespace Broiler.Regex.Tests;

/// <summary>
/// What <see cref="BroilerRegex.Program"/> hands to a caller that executes a pattern itself: a program that can be read
/// whole through its public members, that nothing public can change, and whose form has a number.
/// </summary>
public class ProgramHandOverTests
{
    /// <summary>
    /// The operations of form 1. <b>When this fails, move <see cref="RegexProgram.FormVersion"/> with it</b>: a caller that
    /// executes programs knows these operations by these numbers, and refuses any other form.
    /// </summary>
    [Fact]
    public void Form_1_has_these_operations_under_these_numbers()
    {
        Assert.Equal(1, RegexProgram.FormVersion);
        Assert.Equal(
            [
                "Literal 0", "Class 1", "AnyButLineTerminator 2", "Any 3", "Choice 4", "Goto 5", "SavePosition 6",
                "ClearCaptures 7", "SetCounter 8", "IncrementCounter 9", "ExitAtMaximum 10", "EnterBelowMinimum 11",
                "RejectEmptyIteration 12", "Succeed 13", "LiteralIgnoringCase 14", "ClassIgnoringCase 15",
                "CanonicalClass 16", "LineStart 17", "LineEnd 18", "WordEdge 19", "NotWordEdge 20", "Backreference 21",
                "BackreferenceIgnoringCase 22", "OpenLookaround 23", "CloseLookaround 24", "GreedyRun 25",
                "LazyRun 26", "AtomRun 27", "StringClass 28"
            ],
            Enum.GetValues<RegexOp>().OrderBy(static op => (int)op).Select(static op => op + " " + ((int)op).ToString(System.Globalization.CultureInfo.InvariantCulture)));
    }

    [Theory]
    [InlineData(typeof(RegexProgram))]
    [InlineData(typeof(RegexInstruction))]
    [InlineData(typeof(RegexStrings))]
    public void Nothing_public_builds_or_changes_what_is_handed_over(Type type)
    {
        Assert.Empty(type.GetConstructors());
        Assert.Empty(type.GetFields());
        Assert.DoesNotContain(type.GetProperties(), static property => property.SetMethod is { IsPublic: true });

        // No member answers an array, which a caller could write to.
        Assert.DoesNotContain(type.GetMethods(BindingFlags.Public | BindingFlags.Instance | BindingFlags.DeclaredOnly), static method => method.ReturnType.IsArray);
    }

    [Fact]
    public void The_program_says_what_the_pattern_says_of_its_groups()
    {
        var regex = TestRegex.Compile("(a)(?:b|(c))\\1", "u");

        Assert.Same(regex.Program, regex.Program);
        Assert.Equal(regex.CaptureCount, regex.Program.CaptureCount);
        Assert.Equal(regex.SlotCount, regex.Program.SlotCount);
        Assert.True(regex.Program.RegisterCount >= regex.Program.SlotCount);
        Assert.True(regex.Program.Unicode);
        Assert.False(TestRegex.Compile("a").Program.Unicode);
        Assert.Equal(RegexOp.Succeed, regex.Program.Code[^1].Op);

        var reference = Assert.Single(regex.Program.Code.ToArray(), static ins => ins.Op == RegexOp.Backreference);
        Assert.Equal([1], regex.Program.ReferencedGroups(reference.A, reference.B).ToArray());
    }

    /// <summary>Every string of a class of strings is found by the keys, once, longest first within a key, read either way.</summary>
    [Theory]
    [InlineData("[\\q{abc|ad|b|bcd|ab|zz}x]", "v", "ab abc ad bcd zz", false, false)]
    [InlineData("(?<=[\\q{abc|ad|b|bcd|ab|zz}x])", "v", "ab abc ad bcd zz", true, false)]
    [InlineData("[\\q{ABC|Ad}x]", "vi", "abc ad", false, true)]
    public void A_table_of_strings_is_read_whole_by_its_keys(string pattern, string flags, string strings, bool rightToLeft, bool folded)
    {
        var program = TestRegex.Compile(pattern, flags).Program;
        Assert.Equal(1, program.StringTableCount);
        var table = program.Strings(Assert.Single(program.Code.ToArray(), static ins => ins.Op == RegexOp.StringClass).A);
        Assert.Equal((rightToLeft, folded), (table.RightToLeft, table.Folded));

        var found = new List<string>();
        for (var index = 0; index < table.KeyCount; index++)
        {
            Assert.True(index == 0 || table.Key(index - 1) < table.Key(index), "the keys ascend");
            var length = int.MaxValue;
            for (var member = table.FirstMember(table.Key(index)); member < table.Count; member = table.NextMember(member))
            {
                var text = table.Text(member).ToArray();
                Assert.Equal(table.Key(index), rightToLeft ? text[^1] : text[0]);
                Assert.True(text.Length <= length, "longest first");
                length = text.Length;
                found.Add(string.Concat(text.Select(char.ConvertFromUtf32)));
            }
        }

        Assert.Equal(table.Count, found.Count);
        Assert.Equal(strings.Split(' '), found.Order(StringComparer.Ordinal));
    }
}
