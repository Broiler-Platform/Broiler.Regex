// SPDX-FileCopyrightText: 2026 Broiler Platform contributors
// SPDX-License-Identifier: Apache-2.0
//
// HAIRS Code Assurance
// --------------------
// Relevant units:   1
// Annotated:        1/1
// Exempt:           7
// Human-reviewed:   0/1
// IP risk:          None
// Security risk:    Medium
// Criteria:         1/0
// Resource impact:  0/10 max
// Unverified:       1
//
// GENERATED - DO NOT EDIT MANUALLY

namespace Broiler.Regex.Engine;

/// <summary>
/// One instruction of a <see cref="RegexProgram"/>, a step of the matcher ECMA-262 §22.2.2 builds for a pattern: an
/// operation, its three operands, the direction it reads in and its cost in work units (decision D8 of Broiler.VM's
/// JSD-0081). It is written once, by the compiler, and never changed.
/// </summary>
// Hairs-AI:           Origin=AI; Spec=JSD-0081 decision D8; IP=None; Security=Medium; Resources=0; Fingerprint=A00032
// Hairs-Falsified-If: an instruction's operation, an operand, its cost or its direction reads back other than the value it was made with
// Hairs-Human:        PENDING
public readonly struct RegexInstruction
{
    /// <summary>An instruction of <paramref name="op"/> with its operands, its cost and its direction.</summary>
    // Hairs-AI:           Origin=AI; IP=None; Security=Low; Resources=0; Fingerprint=CC5D98
    // Hairs-Human:        PENDING
    internal RegexInstruction(RegexOp op, int a, int b, int c, int cost, bool rightToLeft)
    {
        Op = op;
        A = a;
        B = b;
        C = c;
        Cost = cost;
        RightToLeft = rightToLeft;
    }

    /// <summary>What the instruction does; <see cref="RegexOp"/>'s members cite the clause each lowers.</summary>
    public RegexOp Op { get; }

    /// <summary>The first operand, as <see cref="RegexOp"/>'s member names it.</summary>
    public int A { get; }

    /// <summary>The second operand, as <see cref="RegexOp"/>'s member names it.</summary>
    public int B { get; }

    /// <summary>The third operand, as <see cref="RegexOp"/>'s member names it.</summary>
    public int C { get; }

    /// <summary>
    /// The units the machine charges before it dispatches the instruction: one for the dispatch, as decision D8 counts
    /// it, plus, for a class test, the class's weight (<see cref="RegexProgram.ClassWeight"/>) for each code point the
    /// test searches it for (<see cref="RegexProgram.ClassCost"/>), and for <see cref="RegexOp.WordEdge"/> and
    /// <see cref="RegexOp.NotWordEdge"/> the word class's weight for each of the two characters they test. Every
    /// other instruction, a <see cref="RegexOp.ClearCaptures"/> of any width and a look-around's two included, costs one;
    /// a back-reference charges its capture's length in code units on top when it runs, as that length is not known
    /// before. How the units are charged is <see cref="RegexMachine"/>'s remarks, "Charging".
    /// </summary>
    public int Cost { get; }

    /// <summary>
    /// Whether the instruction reads right to left: it stands in a look-behind's body, which ECMA-262 compiles with
    /// direction backward (§22.2.2.6, Assertion :: <c>(?&lt;=</c> Disjunction <c>)</c>, step 1). A character or class
    /// instruction then reads the character that ends at the index and moves the index to where it starts, and a
    /// back-reference compares its capture with the characters that end at the index. Every other instruction reads no
    /// direction.
    /// </summary>
    public bool RightToLeft { get; }
}
